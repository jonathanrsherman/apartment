"""Sync the unique Craigslist posts supplied in chat to every apartment-map data copy."""
import csv
import json
import shutil
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parent
CANONICAL = ROOT.parent / "apartment_search_2026" / "apartment_search_2026.csv"
CSV_COPIES = [ROOT / "data/apartment_search_2026.csv", Path.home() / "Documents/Codex/apartment_search_2026.csv"]
LISTINGS = ROOT / "data/listings.json"
LOCATIONS = ROOT / "data/apartments.geojson"
EXTRA_FIELDS = ["Advertised Price", "Description"]

NEW = [
    {
        "post_id": "7998459309",
        "posted": "about 8 hours ago",
        "location": "Financial District (neighborhood only)",
        "precision": "Approximate area",
        "coordinates": [-74.0091, 40.7075],
        "Title": "SHARED LOFT! We need new roommate Dec 1st. We are 23-31. 5000 sqft",
        "Neighborhood": "Financial District, Manhattan",
        "Street Address": "Not stated; Financial District only",
        "No of Beds": "6 apartment total; 1 private room",
        "No of Baths": "3 apartment total; no private bath",
        "Price/Month": "3150",
        "Advertised Price": "",
        "Utilities/Amenities": "Private room about 16×16 ft; optional furnishings; two walls of windows; sound insulation; closet; shared 5,000-ft² loft; washer/dryer in unit; dishwasher; projector; ping pong; cleaner; no parking; no smoking; utilities estimated $150–$300 per person monthly in addition to rent",
        "Access to Subway": "Not stated",
        "Date Available": "Dec 1 (year not stated in post); listing metadata also says available now",
        "Square Footage": "5000 entire apartment; room about 256",
        "Security Deposit": "Not stated",
        "Broker": "Current roommate Justin (as stated)",
        "Broker's Fee": "Not stated",
        "Description": "One roommate is moving out after five years. The household describes five remaining roommates in their mid-to-late 20s, a mix of men and women. The private bedroom is about 16×16 ft with two walls of windows, insulated walls, a California-style closet, and optional furniture at no extra charge. The shared loft has six bedrooms and three full bathrooms. The roommates describe it as clean, generally quiet on weekdays, and social on weekends. Shared amenities include an in-unit washer/dryer, a guest/storage room, a 140-inch projector with surround sound, dishwasher, and ping pong table. Rent is $3,150/month plus one-sixth of utilities, described as about $150–$300 per person monthly. The post asks prospective roommates to arrange a virtual or in-person visit. The post warns that ads listing this room below $3,150 may be fake. Exact building address was not supplied."
    },
    {
        "post_id": "7992968319",
        "posted": "10 days ago",
        "location": "East Village (neighborhood only)",
        "precision": "Approximate area",
        "coordinates": [-73.9835, 40.7270],
        "Title": "Private room in Luxury Building, East Village!",
        "Neighborhood": "East Village, Manhattan",
        "Street Address": "Not stated; East Village named in title and body",
        "No of Beds": "3 apartment total; 1 private room",
        "No of Baths": "1 apartment total; metadata says private bath",
        "Price/Month": "",
        "Advertised Price": "$400 advertised",
        "Utilities/Amenities": "Furnished shared apartment; full-size bed, desk, closet; doorman, gym, courtyard, rooftop, laundry service; housekeeping, internet, electricity, air conditioning and SmartTV described; cats and dogs allowed per metadata; garage and washer/dryer hookups per metadata. Post says photos are for reference. Verify actual monthly rent, bathroom arrangement and inclusions.",
        "Access to Subway": "Post claims F, G, B and Q nearby; verify routes and distance",
        "Date Available": "Not stated; flexible terms of 1 month or more",
        "Square Footage": "Not stated",
        "Security Deposit": "Not stated",
        "Broker": "Not stated",
        "Broker's Fee": "Not stated",
        "Description": "Post advertises a private furnished bedroom in a shared East Village apartment. It says the unit will have new furniture and that the pictures are for reference. The headline shows $400, while the body says the advertised price is based on short stays and discounted rent is available for stays of six months or more; the actual monthly rate is not clear. The description says the apartment has three bedrooms and one bathroom, while the metadata says private bath. It lists a doorman, gym, courtyard, rooftop, laundry service, housekeeping, high-speed internet, electricity, air conditioning, and SmartTV. A full-size bed, desk, chair, and closet are described for the room. Flexible terms of one month or more and video or in-person showings are offered. The Craigslist breadcrumb says Queens even though the title and body say East Village; location needs confirmation."
    },
    {
        "post_id": "7988691324",
        "posted": "18 days ago; updated 4 days ago",
        "location": "Eldridge St & Grand St (intersection)",
        "precision": "Approximate area",
        "coordinates": [-73.9922, 40.7177],
        "Title": "Large Furnished bedroom Available for Short term",
        "Neighborhood": "Lower East Side, Manhattan",
        "Street Address": "Eldridge St near Grand St; street number not stated",
        "No of Beds": "2 apartment total; 1 private room",
        "No of Baths": "1 shared",
        "Price/Month": "1950",
        "Advertised Price": "",
        "Utilities/Amenities": "Large furnished bedroom; two windows; desk; queen bed; shared living room and kitchen; no laundry on site; no parking; short-term stay",
        "Access to Subway": "About one block from B/D subway, as stated",
        "Date Available": "Not stated; short-term",
        "Square Footage": "Not stated",
        "Security Deposit": "Not stated",
        "Broker": "Not stated",
        "Broker's Fee": "Not stated",
        "Description": "Large furnished room in a two-bedroom apartment on Eldridge Street near Grand Street. The room has two windows, a desk, and a queen-size bed. Living room and kitchen are shared. The post says it is one block from the B/D subway and about five blocks from Little Italy and SoHo. No street number or move-in date was supplied."
    },
    {
        "post_id": "7992775122",
        "posted": "11 days ago",
        "location": "118 Eldridge St, New York, NY 10002",
        "precision": "Supplied address",
        "coordinates": [-73.9920, 40.7184],
        "Title": "Private room in Two Bridges/Chinatown",
        "Neighborhood": "Two Bridges / Chinatown, Manhattan",
        "Street Address": "118 Eldridge St, Manhattan, NY 10002",
        "No of Beds": "3 apartment total; 1 private room (header says 1BR)",
        "No of Baths": "1 shared",
        "Price/Month": "1300",
        "Advertised Price": "",
        "Utilities/Amenities": "Private room on second floor; no laundry on site; street parking; new lease described; header advertises 100 ft²",
        "Access to Subway": "Post says Grand St B/D about 2 minutes; J/M/Z/F and buses about 3 minutes",
        "Date Available": "Now (as stated; exact date unspecified)",
        "Square Footage": "100 room (advertised in header)",
        "Security Deposit": "Not stated",
        "Broker": "Potential flatmate Jimmy (as stated)",
        "Broker's Fee": "Not stated",
        "Description": "Seeking a flatmate for one room in a three-bedroom, one-bath apartment at 118 Eldridge Street. The headline labels the post 1BR/1Ba, while the body says the apartment is 3bed/1bath; the latter appears to describe the full apartment. The unit is on the second floor. The post claims Grand Street B/D is about two minutes away, with J/M/Z/F trains and buses about three minutes away. It mentions nearby laundromats, groceries, pharmacies, restaurants, and cafes. Verify lease details and availability directly."
    },
    {
        "post_id": "7990692846",
        "posted": "14 days ago; updated 7 days ago",
        "location": "279 Broome St, New York, NY 10002",
        "precision": "Supplied address",
        "coordinates": [-73.9910, 40.7188],
        "Title": "Big, sunny, quiet, top floor bedroom in Lower East Side 2br",
        "Neighborhood": "Lower East Side, Manhattan",
        "Street Address": "279 Broome St, New York, NY 10002",
        "No of Beds": "2 apartment total; 1 private room",
        "No of Baths": "Shared; count not stated",
        "Price/Month": "2000",
        "Advertised Price": "",
        "Utilities/Amenities": "Sunny courtyard-facing room, about 128 ft² per body; sixth-floor walk-up; roof access; furnished or unfurnished; fold-out couch in living room; no laundry on site; no parking; no smoking; LGBT+ friendly required; $50k+ income preferred",
        "Access to Subway": "Post says B/D/J/F/M about 5 minutes; 6 about 12–15; C/E about 20; L about 25",
        "Date Available": "2027-01-01; month-to-month possible, longer term preferred",
        "Square Footage": "128 room (approximate, from body)",
        "Security Deposit": "Not stated",
        "Broker": "Current roommate / tenant (not named)",
        "Broker's Fee": "Not stated",
        "Description": "Private room at 279 Broome Street near Allen Street, available January 2027. The current roommate describes a queer-friendly, easygoing home and requests a short introduction from applicants. The room is about 11 ft 9 in by 10 ft 2 in, roughly 128 ft², faces the courtyard, gets southern light, and is described as quiet. It can be furnished or unfurnished. The apartment is a sixth-floor walk-up with roof access, gas stove, regular-size fridge, living-room fold-out couch, TV, and dining table. Month-to-month is acceptable, though longer term is preferred. The post says no smoking, favors applicants who do not work from home, and prefers income of $50,000 or more. The roommate states they will handle household supplies, cleaning, and landlord contact."
    },
    {
        "post_id": "7995721842",
        "posted": "5 days ago",
        "location": "Orchard St & Canal St (intersection)",
        "precision": "Approximate area",
        "coordinates": [-73.9910, 40.7158],
        "Title": "Bright lights large room 1/1/27",
        "Neighborhood": "Lower East Side / Chinatown, Manhattan",
        "Street Address": "Orchard St near Canal St; street number not stated",
        "No of Beds": "3 apartment total; 1 private room",
        "No of Baths": "2 apartment total; room uses shared bath",
        "Price/Month": "1875",
        "Advertised Price": "",
        "Utilities/Amenities": "Unfurnished private room; second-floor walk-up; no laundry on site, laundromat nearby; street parking; no smoking; heat and hot water stated; utilities estimated $50–$100 monthly; one-month deposit; sublet agreement",
        "Access to Subway": "Post claims F about 5–10 minutes and 4/5/6/J/M/Z/A/C/E nearby; verify",
        "Date Available": "2027-01-01",
        "Square Footage": "250 room (advertised in header)",
        "Security Deposit": "One month rent (as stated)",
        "Broker": "Not stated",
        "Broker's Fee": "Not stated",
        "Description": "Private unfurnished bedroom in a calm home near Orchard and Canal Streets, available January 1, 2027. The post describes a three-bedroom, two-bath apartment, with one shared bathroom for this room. Short- or long-term occupancy and a sublet agreement are offered. Monthly rent is $1,875; utilities are estimated at $50–$100 depending on season, while heat and hot water are mentioned separately. One-month deposit. Second-floor walk-up, with a laundromat about two minutes away. The post requests responsible nonsmoking professionals and cites nearby groceries, restaurants, NYU, and subway options."
    },
    {
        "post_id": "7995418881",
        "posted": "6 days ago; updated 6 days ago",
        "location": "Lower East Side (neighborhood only)",
        "precision": "Approximate area",
        "coordinates": [-73.9870, 40.7180],
        "Title": "Lower east side Furnished Bedroom",
        "Neighborhood": "Lower East Side, Manhattan",
        "Street Address": "Not stated; Lower East Side only",
        "No of Beds": "2 apartment total; 1 private room",
        "No of Baths": "1 shared",
        "Price/Month": "2000",
        "Advertised Price": "",
        "Utilities/Amenities": "Furnished private room in high-rise; 24-hour doorman; laundry in building; wheelchair accessible per metadata; air conditioning; street parking; no smoking or pets; post says cable, electricity, gas and Wi-Fi included",
        "Access to Subway": "Near F train at Essex–Delancey, as stated; exact distance not supplied",
        "Date Available": "Not stated",
        "Square Footage": "700 entire apartment (advertised in header)",
        "Security Deposit": "Not stated",
        "Broker": "Not stated",
        "Broker's Fee": "Not stated",
        "Description": "Furnished private bedroom in a two-bedroom, one-bath Lower East Side high-rise. The post describes a quiet street, 24-hour doorman, laundry room, nearby private parks, Trader Joe's, Essex–Delancey F train, and access to the FDR. It says cable, electricity, gas, and Wi-Fi are included. The Craigslist metadata lists 700 ft², apparently for the apartment rather than the private room, plus wheelchair access, air conditioning, and street parking. No smoking or pets. No exact address or move-in date was supplied."
    },
    {
        "post_id": "7989887505",
        "posted": "16 days ago; updated about 23 hours ago",
        "location": "Avenue A & E 14th St (intersection)",
        "precision": "Approximate area",
        "coordinates": [-73.9806, 40.7307],
        "Title": "East Village Great Location",
        "Neighborhood": "East Village, Manhattan",
        "Street Address": "Avenue A near E 14th St; street number not stated",
        "No of Beds": "2 apartment total; 1 private room",
        "No of Baths": "1 shared",
        "Price/Month": "2400",
        "Advertised Price": "",
        "Utilities/Amenities": "Unfurnished room; large window and hardwood floors; sunny renovated two-bedroom apartment with shared living room and renovated windowed kitchen; dishwasher and microwave; on-site laundry; elevator; air conditioning; no parking. Post says electricity, heat, water and gas are included in rent; verify terms.",
        "Access to Subway": "Post says Union Square transit and the 14th Street L train are accessible; exact walking times not stated",
        "Date Available": "Now (as stated; exact date unspecified)",
        "Square Footage": "1000 entire apartment (advertised in header)",
        "Security Deposit": "Not stated",
        "Broker": "Roommate / apartment share poster (not named)",
        "Broker's Fee": "No fee (as advertised)",
        "Description": "No-fee East Village apartment share offering one unfurnished bedroom in a two-bedroom, one-bath apartment on Avenue A near 14th Street. The poster seeks a professional roommate. The apartment is described as modern, renovated, large and sunny, with a living room, closet space, hardwood floors, a windowed kitchen, dishwasher and microwave. Building amenities include an elevator and on-site laundry. The post says $2,400 monthly rent includes electricity, heat, water, gas and air conditioning. No parking. The poster mentions Union Square transit and the 14th Street L train and requests a LinkedIn profile as a reference. No building number was supplied."
    },
    {
        "post_id": "7997274174",
        "posted": "2 days ago; updated 2 days ago",
        "location": "East Village (neighborhood only)",
        "precision": "Approximate area",
        "coordinates": [-73.9835, 40.7270],
        "Title": "Spacious Room in Convenient East Village Location",
        "Neighborhood": "East Village, Manhattan",
        "Street Address": "Not stated; East Village only",
        "No of Beds": "3 apartment total; 1 private room",
        "No of Baths": "Shared; count not stated",
        "Price/Month": "2090",
        "Advertised Price": "",
        "Utilities/Amenities": "Elevator; laundry in building; 24-hour security; outdoor courts, gym/track and green space; optional indoor gym membership; café and study space; no smoking or pets; detached garage listed in metadata but parking terms not stated. Heat, air conditioning, water and electricity included; internet about $20 extra monthly.",
        "Access to Subway": "Post says 1st Avenue L train and uptown buses are about a 5-minute walk; Union Square about 15 minutes",
        "Date Available": "Nov 15 (year not stated); flexible mid-November to early December; stay through at least early October 2027",
        "Square Footage": "Not stated",
        "Security Deposit": "Not stated",
        "Broker": "Two current roommates (not named)",
        "Broker's Fee": "Not stated",
        "Description": "Two current roommates in their 30s seek someone for an open private bedroom in a three-bedroom East Village apartment. The post aims for a mid-November to early-December move-in and a stay through at least early October 2027, possibly longer. The building has elevator access, laundry and 24-hour security. The community offers free outdoor table-tennis, basketball and volleyball courts, an outdoor gym/track and green space; an indoor gym is available with membership. The listed $2,090 rent includes heat, air conditioning, water and electricity, with internet about $20/month extra. The post says the 1st Avenue L train, buses and groceries are about five minutes away and Union Square about fifteen minutes. It states no smoking, vaping or pets, and asks applicants for proof of income, bank statements and a credit snapshot. The poster states a preference for a male roommate aged 26–39; this is the poster's wording, not a dashboard filter. No exact street address was supplied."
    },
    {
        "post_id": "7986519186",
        "posted": "22 days ago; updated 7 days ago",
        "location": "E 13th St & 1st Ave (intersection)",
        "precision": "Approximate area",
        "coordinates": [-73.9833, 40.7304],
        "Title": "HUGE Room with Private 1/2 BATH! W/D in-unit, outdoor space!",
        "Neighborhood": "East Village, Manhattan",
        "Street Address": "E 13th St at 1st Ave; building number not stated",
        "No of Beds": "2 apartment total; 1 private room with office alcove",
        "No of Baths": "1.5 apartment total; private half bath for room",
        "Price/Month": "3500",
        "Advertised Price": "",
        "Utilities/Amenities": "Very large studio-like room; attached office alcove; private half bath; outdoor access; exposed brick; granite counters; washer/dryer in unit; dishwasher; street parking per metadata",
        "Access to Subway": "Not stated",
        "Date Available": "Now (as stated; exact date unspecified)",
        "Square Footage": "Not stated",
        "Security Deposit": "Not stated",
        "Broker": "Not stated",
        "Broker's Fee": "Not stated",
        "Description": "Large room in an updated two-bedroom apartment at East 13th Street and First Avenue. The poster describes it as studio-like, with an attached office alcove, access to outdoor space and a private half bath. Other features mentioned are exposed brick, granite countertops, a dishwasher and in-unit washer/dryer. The phrase 'whole basement' appears in the post but the exact layout and exclusive use are unclear. The post advertises $3,500 per month and availability now. No building number was given."
    },
    {
        "post_id": "7981785396",
        "posted": "about a month ago; updated 10 days ago",
        "location": "Columbus Circle (area only)",
        "precision": "Approximate area",
        "coordinates": [-73.9819, 40.7681],
        "Title": "Bedroom available near Central Park",
        "Neighborhood": "Midtown / Columbus Circle, Manhattan",
        "Street Address": "Not stated; described as near Central Park and Columbus Circle",
        "No of Beds": "2 apartment total; 1 private room",
        "No of Baths": "1.5 shared",
        "Price/Month": "2000",
        "Advertised Price": "",
        "Utilities/Amenities": "Furnished room; large rooms; elevator building; laundry on site or nearby laundromat; off-street parking and EV charging per metadata; air conditioning; no smoking",
        "Access to Subway": "Poster claims trains one minute away; lines and exact location not stated",
        "Date Available": "Now (metadata); body says available in October, so timing needs confirmation",
        "Square Footage": "1500 entire apartment (advertised in header)",
        "Security Deposit": "Not stated",
        "Broker": "Current roommate (not named)",
        "Broker's Fee": "Not stated",
        "Description": "Private room in a furnished two-bedroom, one-and-a-half-bath apartment described as near Central Park and Columbus Circle. The poster mentions an elevator building, laundry, air conditioning, off-street parking and EV charging in metadata. The body also lists many destinations across Midtown and says trains are a minute away, but gives no address or train lines. A calm, clean, nonsmoking professional is sought. Month-to-month is preferred, with two- or three-month increments possible. The listing metadata says available now, while the body says the room was available in October; confirm current availability."
    },
    {
        "post_id": "7985835135",
        "posted": "23 days ago; updated 2 days ago",
        "location": "Midtown West / Hell's Kitchen (neighborhood only)",
        "precision": "Approximate area",
        "coordinates": [-73.9912, 40.7643],
        "Title": "Sunny and spacious private room Hells kitchen",
        "Neighborhood": "Hell's Kitchen / Midtown West, Manhattan",
        "Street Address": "Not stated; Hell's Kitchen only",
        "No of Beds": "1 bedroom apartment flexed; rented room is private",
        "No of Baths": "1 shared via common foyer",
        "Price/Month": "2500",
        "Advertised Price": "",
        "Utilities/Amenities": "Furnished room with bed, desk, chair, closet, mini fridge, window A/C and ceiling fan; paid laundry in basement; elevator; no pets, smoking, drugs, street shoes or overnight guests; utilities and Wi-Fi included; biweekly cleaning split at about $130 per session",
        "Access to Subway": "Poster says A/B/C/D, 1 and N/Q/R/W are about 5–10 minutes away",
        "Date Available": "2026-11-01 (body); metadata also says available now",
        "Square Footage": "Not stated",
        "Security Deposit": "One month rent; first month rent also due at signing",
        "Broker": "Current roommate (not named)",
        "Broker's Fee": "Not stated",
        "Description": "Furnished private room in a top-floor Hell's Kitchen apartment. The poster says the original one-bedroom layout has been flexed: the living area became a second sleeping space, while the foyer and bathroom are shared. The room has a bed with storage, work table, chair, window air conditioner, fan, mini fridge and a large closet. The building has an elevator and paid basement laundry. Utilities, Wi-Fi, heat and hot water are stated as included. Biweekly cleaning is shared, estimated at about $130 per session for the household; clarify each person's share. No pets, smoking, drugs, street shoes or overnight guests. Minimum two months, then month-to-month possible. One month rent plus one month security is due at signing; two references and a background check are requested. No exact address was supplied."
    },
    {
        "post_id": "7995603249",
        "posted": "6 days ago",
        "location": "Midtown West / Hell's Kitchen (neighborhood only)",
        "precision": "Approximate area",
        "coordinates": [-73.9912, 40.7643],
        "Title": "MIDTWN WST APT SHARE – CLEAN, QUIET & PROFSNL",
        "Neighborhood": "Midtown West, Manhattan",
        "Street Address": "Not stated; Midtown West only",
        "No of Beds": "3 apartment total; 1 private room",
        "No of Baths": "1 shared",
        "Price/Month": "1650",
        "Advertised Price": "",
        "Utilities/Amenities": "Furnished room; clean, quiet household; laundry in building; air conditioning; no parking, pets or smoking; single occupant only; utilities quoted as $100/month in addition to rent",
        "Access to Subway": "Close to multiple subway options, as stated; no lines or walk times",
        "Date Available": "Nov 15 (year not stated)",
        "Square Footage": "1000 entire apartment (advertised in header)",
        "Security Deposit": "First month, last month and security deposit required; security amount not stated",
        "Broker": "Maria (as stated; role not specified)",
        "Broker's Fee": "Not stated",
        "Description": "Furnished private room in a three-bedroom, one-bath Midtown West apartment. The poster describes a clean, quiet, respectful household and accepts short- or long-term arrangements for one occupant, with no pets or smoking. Laundry in the building and air conditioning are listed. The post says utilities are $100 per month, apparently on top of $1,650 rent; confirm what the charge includes. First month, last month, security deposit and references are required. The post says 'available Nov 15' without stating a year. No exact address was supplied."
    },
    {
        "post_id": "7994930481",
        "posted": "7 days ago",
        "location": "W 38th St & 9th Ave (intersection)",
        "precision": "Approximate area",
        "coordinates": [-73.9925, 40.7561],
        "Title": "Large furnished room for rent in hell's kitchen",
        "Neighborhood": "Hell's Kitchen / Midtown West, Manhattan",
        "Street Address": "W 38th St near 9th Ave; street number not stated",
        "No of Beds": "2-bedroom flex apartment; 1 private room",
        "No of Baths": "1 shared",
        "Price/Month": "1800",
        "Advertised Price": "",
        "Utilities/Amenities": "Large sunny furnished room; laundry in building; no parking; household seeks female roommate employed outside home, as stated in post",
        "Access to Subway": "Not stated",
        "Date Available": "Dec 1 (year not stated)",
        "Square Footage": "1000 entire apartment (advertised in header)",
        "Security Deposit": "Not stated",
        "Broker": "Current roommate (not named)",
        "Broker's Fee": "Not stated",
        "Description": "Large sunny furnished private room in a two-bedroom flex apartment near West 38th Street and Ninth Avenue. Laundry is in the building. The post says it seeks a female roommate who works outside the home; this is source wording, not a dashboard filter. The headline lists $1,800 monthly rent and 1,000 ft² for the apartment. Available Dec 1, with no year specified. No street number was supplied."
    },
    {
        "post_id": "7991630997",
        "option": "bedroom 1",
        "posted": "13 days ago; updated 5 days ago",
        "location": "Herald Square (area only)",
        "precision": "Approximate area",
        "coordinates": [-73.9872, 40.7496],
        "Title": "Herald Towers 3-bedroom apartment — Bedroom 1",
        "Neighborhood": "Herald Square, Manhattan (post breadcrumb says Bronx)",
        "Street Address": "Herald Towers named; exact unit address not stated",
        "No of Beds": "3 apartment total; private bedroom 1",
        "No of Baths": "1 shared",
        "Price/Month": "1900",
        "Advertised Price": "",
        "Utilities/Amenities": "Furnished rooms per metadata; 24/7 doorman and concierge; fitness center, yoga studio, lounge, game room, rooftop; laundry in building; attached garage and air conditioning per metadata; electricity averages about $35 per roommate monthly",
        "Access to Subway": "Near Herald Square transit, as stated; exact lines and walking times not provided",
        "Date Available": "Nov 1 (year not stated in post); metadata says available now; lease ends 2027-03-01",
        "Square Footage": "Not stated",
        "Security Deposit": "Not stated; management application required",
        "Broker": "Current roommate (not named); applicants apply through building management",
        "Broker's Fee": "No broker fee (as stated)",
        "Description": "Bedroom 1 is advertised at $1,900/month in a three-bedroom, one-bath apartment at Herald Towers. The same Craigslist post offers Bedroom 2 separately at $2,100/month; both are separate tracker rows. Electricity is estimated at about $35 per roommate monthly. The current lease ends March 1, 2027 and renewal is subject to management approval. Applicants must apply through the building management office and provide proof of income or a guarantor. Building amenities described include a doorman and concierge, fitness center, yoga studio, lounge, game room and rooftop terrace. The post says no broker fee. The Craigslist breadcrumb says Bronx, while the body places Herald Towers in Herald Square, Manhattan; confirm location and room details."
    },
    {
        "post_id": "7991630997",
        "option": "bedroom 2",
        "posted": "13 days ago; updated 5 days ago",
        "location": "Herald Square (area only)",
        "precision": "Approximate area",
        "coordinates": [-73.9872, 40.7496],
        "Title": "Herald Towers 3-bedroom apartment — Bedroom 2",
        "Neighborhood": "Herald Square, Manhattan (post breadcrumb says Bronx)",
        "Street Address": "Herald Towers named; exact unit address not stated",
        "No of Beds": "3 apartment total; private bedroom 2",
        "No of Baths": "1 shared",
        "Price/Month": "2100",
        "Advertised Price": "",
        "Utilities/Amenities": "Furnished room per metadata; 24/7 doorman and concierge; fitness center, yoga studio, lounge, game room, rooftop; laundry in building; attached garage and air conditioning per metadata; electricity averages about $35 per roommate monthly",
        "Access to Subway": "Near Herald Square transit, as stated; exact lines and walking times not provided",
        "Date Available": "Nov 1 (year not stated in post); metadata says available now; lease ends 2027-03-01",
        "Square Footage": "Not stated",
        "Security Deposit": "Not stated; management application required",
        "Broker": "Current roommate (not named); applicants apply through building management",
        "Broker's Fee": "No broker fee (as stated)",
        "Description": "Bedroom 2 is advertised at $2,100/month in a three-bedroom, one-bath apartment at Herald Towers. The same Craigslist post offers Bedroom 1 separately at $1,900/month; both are separate tracker rows. Electricity is estimated at about $35 per roommate monthly. The current lease ends March 1, 2027 and renewal is subject to management approval. Applicants must apply through the building management office and provide proof of income or a guarantor. Building amenities described include a doorman and concierge, fitness center, yoga studio, lounge, game room and rooftop terrace. The post says no broker fee. The Craigslist breadcrumb says Bronx, while the body places Herald Towers in Herald Square, Manhattan; confirm location and room details."
    },
    {
        "post_id": "7990187592",
        "posted": "15 days ago",
        "location": "W 28th St & 8th Ave (intersection)",
        "precision": "Approximate area",
        "coordinates": [-73.9940, 40.7488],
        "Title": "Fully Furnished Room and apartment in Lux doorman building",
        "Neighborhood": "Chelsea, Manhattan",
        "Street Address": "W 28th St between 7th and 8th Aves; building number not stated",
        "No of Beds": "2 apartment total; 1 private room",
        "No of Baths": "Count unclear: metadata says 0Ba, body describes a bathroom",
        "Price/Month": "4000",
        "Advertised Price": "",
        "Utilities/Amenities": "Furnished king-size room with Eight Sleep bed, dresser, smart TV; bedrooms on opposite sides; equipped kitchen, Bosch appliances, in-unit laundry; doorman, elevator, fitness center, rooftop, club and library coworking lounge; no pets, smoking or vaping; shoes off; internet and Con Ed extra",
        "Access to Subway": "Post says 1/2/3 and A/C/E about 2–3 minutes away; near Penn Station",
        "Date Available": "Nov 1 (year not stated); metadata says available now; 3–6 month term",
        "Square Footage": "1100 entire apartment (advertised in header)",
        "Security Deposit": "One month rent",
        "Broker": "Current resident (not named); direct arrangement, not a sublet",
        "Broker's Fee": "No broker fee (as stated)",
        "Description": "Private furnished king-size room in a two-bedroom Chelsea condo on West 28th Street between Seventh and Eighth Avenues. The room has an Eight Sleep bed, dresser, end table and smart TV; bedrooms are on opposite sides of the apartment. The apartment has an equipped kitchen, Bosch appliances, in-unit laundry, natural light and a bathroom with a bidet. Building amenities include a 24/7 doorman, elevator, two-level fitness center, rooftop grilling area, club lounge and library coworking lounge. Rent is $4,000/month plus internet and Con Ed. One-month security deposit, no broker fee, three-month minimum and six-month maximum. No pets, smoking or vaping; shoes off at the door. The header says 0 bathrooms while the body describes a bathroom, so the count needs confirmation. No building number was supplied."
    },
    {
        "post_id": "7995407289",
        "posted": "6 days ago; updated about 6 hours ago",
        "location": "Murray Hill (neighborhood only)",
        "precision": "Approximate area",
        "coordinates": [-73.9755, 40.7468],
        "Title": "Apartment share in high-end Murray Hill building",
        "Neighborhood": "Murray Hill, Manhattan",
        "Street Address": "Not stated; Murray Hill only",
        "No of Beds": "1 apartment bedroom occupied by owner; renter sleeps in living room, not private",
        "No of Baths": "1.5 per header; body says 2 baths; private bath metadata",
        "Price/Month": "1875",
        "Advertised Price": "",
        "Utilities/Amenities": "Furnished living-room sleeping space on sofa; East River and UN views; balcony; doorman, pool, gym, sauna, lounge and rooftop; laundry on site; air conditioning; street parking; no smoking; listing says amenities included but utilities shared",
        "Access to Subway": "Not stated",
        "Date Available": "Not stated",
        "Square Footage": "1000 entire apartment (advertised in header)",
        "Security Deposit": "Not stated",
        "Broker": "Male apartment owner (as stated)",
        "Broker's Fee": "Not stated",
        "Description": "This is a shared one-bedroom apartment, not a private bedroom. The male owner occupies the bedroom; the renter would sleep on a sofa in the large living room. The post describes a high floor, East River views, balcony, office area, separate dining area, doorman, indoor pool, gym, sauna, lounges and rooftop. It advertises $1,875 and says amenities are included, while also saying utilities are shared; confirm the total monthly cost. The header says 1.5 baths, the body says two baths, and metadata marks a private bath, so bathroom access needs confirmation. The post states it seeks a male roommate. No exact address or move-in date was supplied."
    },
    {
        "post_id": "7995031134",
        "posted": "7 days ago; updated a day ago",
        "location": "E 20th St (street only, Gramercy)",
        "precision": "Approximate area",
        "coordinates": [-73.9790, 40.7354],
        "Title": "King/Queen 2BR/1BA Apts Available for Nov, 1 YR, Gas/Electric Inc.",
        "Neighborhood": "Gramercy / East 20th Street, Manhattan",
        "Street Address": "E 20th St; street number not stated",
        "No of Beds": "2 apartment total; private room in roommate share",
        "No of Baths": "1 shared",
        "Price/Month": "",
        "Advertised Price": "$2,584 advertised",
        "Utilities/Amenities": "Unfurnished; king/queen bed fit; hardwood floors; microwave and dishwasher; elevator, laundry, bike storage, two gyms, running track, sports courts and green space; gas/electric included per title; off-street parking per metadata; no smoking. Header says 208 ft² while body says 941 ft² apartment.",
        "Access to Subway": "Not stated",
        "Date Available": "Nov 29 (year not stated); body says November to mid-December availability; 1-year lease",
        "Square Footage": "208 room (advertised in header); 941 entire apartment (body)",
        "Security Deposit": "Not stated",
        "Broker": "Jennifer O, Voro Real Estate (as stated)",
        "Broker's Fee": "Not stated",
        "Description": "Multiple unfurnished private-room shares in two-bedroom, one-bath apartments on East 20th Street. The header advertises $2,584 and labels the rent period weekly, while the body describes room prices starting in the $2,500s and a one-year lease; a monthly price is not established reliably, so Price/Month is blank. The full apartment is said to start in the $5,200s. All roommates sign one lease together; no short-term option. Body states 941 ft² for the apartment and the header lists 208 ft², likely a room. Amenities listed include elevator, laundry, free bike storage, two gyms, outdoor track, sports courts and green space. The title says gas/electric included. Exact street number and fee terms were not supplied."
    },
    {
        "post_id": "7995031437",
        "posted": "7 days ago; updated a day ago",
        "location": "E 20th St (street only, Gramercy)",
        "precision": "Approximate area",
        "coordinates": [-73.9790, 40.7354],
        "Title": "Massive 3 Bed/2 Bath Roommate Shares, 1211 sq ft, Nov, 1 YR",
        "Neighborhood": "Gramercy / East 20th Street, Manhattan",
        "Street Address": "E 20th St; street number not stated",
        "No of Beds": "3 apartment total; private room in roommate share",
        "No of Baths": "2 apartment total; private bath listed in metadata for some room",
        "Price/Month": "2971",
        "Advertised Price": "",
        "Utilities/Amenities": "Unfurnished; king/queen bed fit; hardwood floors; microwave and dishwasher; elevator, laundry, bike storage, two gyms, running track, sports courts and green space; off-street parking per metadata; no smoking",
        "Access to Subway": "Not stated",
        "Date Available": "Nov 30 (year not stated); body says November to mid-December availability; 1-year lease",
        "Square Footage": "203 room (advertised in header); 1211 entire apartment (body)",
        "Security Deposit": "Not stated",
        "Broker": "Jennifer O, Voro Real Estate (as stated)",
        "Broker's Fee": "Not stated",
        "Description": "Multiple unfurnished private-room shares in three-bedroom, two-bath apartments on East 20th Street. The header advertises $2,971/month, while the body says room prices start in the $2,500s to $2,900s with en-suite options; confirm the rate for a specific room. The full apartment is described as starting in the $8,300s. All roommates sign one one-year lease together; no short-term rental. The body says 1,211 ft² for the apartment and the header says 203 ft², likely a room. Amenities include elevator, laundry, bike storage, two gyms, outdoor running track, sports courts and green space. Exact street number and fee terms were not supplied."
    },
    {
        "post_id": "7987495449",
        "posted": "20 days ago; updated a day ago",
        "location": "9th Ave & W 21st St (intersection)",
        "precision": "Approximate area",
        "coordinates": [-74.0036, 40.7449],
        "Title": "Extra Large Furnished Bedroom",
        "Neighborhood": "Chelsea, Manhattan",
        "Street Address": "9th Ave near W 21st St; building number not stated",
        "No of Beds": "1 private room; apartment total not stated",
        "No of Baths": "Metadata says private bath; body says shared bathroom access",
        "Price/Month": "1100",
        "Advertised Price": "",
        "Utilities/Amenities": "Extra-large furnished room with king bed, bureau, tables, reading lamps, chair and desk; electricity, heat and high-speed internet included; in-unit washer/dryer and off-street parking per metadata; cats/dogs allowed per metadata; no smoking",
        "Access to Subway": "Major transit nearby, as stated; lines and walking times not stated",
        "Date Available": "Now (as stated; exact date unspecified)",
        "Square Footage": "Not stated",
        "Security Deposit": "Not stated",
        "Broker": "Not stated",
        "Broker's Fee": "Not stated",
        "Description": "Furnished private bedroom near Ninth Avenue and West 21st Street, with king-size bed, bureau, end tables, lamps, club chair and compact desk. The body says electricity, heat and high-speed internet are included and that kitchen and bathroom facilities are shared. Craigslist metadata instead labels a private bath and lists in-unit laundry, off-street parking and cats/dogs allowed; confirm these details. The post asks prospective renters for a brief introduction, work schedule and target move-in date. No building number was supplied."
    },
    {
        "post_id": "7998584001",
        "posted": "about 5 hours ago",
        "location": "8th Ave & W 19th St (intersection)",
        "precision": "Approximate area",
        "coordinates": [-74.0009, 40.7429],
        "Title": "Bright Master Suite With Private Bath Fully Furnished & Move-In Ready",
        "Neighborhood": "Chelsea, Manhattan",
        "Street Address": "8th Ave near W 19th St; building number not stated",
        "No of Beds": "1 private room; apartment total not stated",
        "No of Baths": "Private bath claimed in title/metadata; body does not confirm",
        "Price/Month": "1200",
        "Advertised Price": "",
        "Utilities/Amenities": "Furnished room and apartment; large kitchen and living room; pets allowed per metadata; street parking; no smoking; quiet after 10 PM. Metadata says in-unit washer/dryer, but body says there is none and a laundromat is nearby. Utilities included per body; amount not repeated there.",
        "Access to Subway": "Not stated",
        "Date Available": "Nov 30 (year not stated)",
        "Square Footage": "Not stated",
        "Security Deposit": "Not stated",
        "Broker": "Current roommate (student and parent, as stated)",
        "Broker's Fee": "Not stated",
        "Description": "Furnished room near Eighth Avenue and West 19th Street. The title and metadata claim a private bath, but the body does not describe one. Metadata also lists an in-unit washer/dryer, while the body explicitly says there is no washer/dryer and a laundromat is nearby; treat laundry as unverified. The body says rent and utilities are included but omits the amount; the $1,200 monthly figure comes from the headline. The poster requests quiet after 10 PM and a clean living area, and says preference goes to applicants over 25, working professionals or postgraduate learners. Pets are marked allowed in metadata. No building number was supplied."
    },
    {
        "post_id": "7987291881",
        "posted": "21 days ago",
        "location": "W 69th St & Columbus Ave (intersection)",
        "precision": "Approximate area",
        "coordinates": [-73.9789, 40.7765],
        "Title": "Room for Rent in a Spacious UWS Brownstone - Private Balcony",
        "Neighborhood": "Upper West Side / Lincoln Square, Manhattan",
        "Street Address": "W 69th St near Columbus Ave; building number not stated",
        "No of Beds": "3 apartment total; 1 private room",
        "No of Baths": "2 shared",
        "Price/Month": "2446",
        "Advertised Price": "",
        "Utilities/Amenities": "Private northeast-facing bedroom and balcony; full-floor brownstone apartment; dishwasher; washer/dryer in building; no parking, pets or smoking; electric stove and oven",
        "Access to Subway": "Not stated",
        "Date Available": "Dec 1 (year not stated)",
        "Square Footage": "Not stated",
        "Security Deposit": "One month rent; first month rent also due",
        "Broker": "Two current roommates (as stated)",
        "Broker's Fee": "Not stated; $300 application fee and $25 credit-check fee stated",
        "Description": "Private room with northeast-facing balcony in a full-floor three-bedroom, two-bath brownstone apartment near West 69th Street and Columbus Avenue. The shared living area is described as spacious, with an electric stove, oven and dishwasher; laundry is in the building. The roommates say they keep a clean, nonsmoking home and cannot accept pets. The landlord requires W-2s, two recent pay stubs, photo ID, $300 application fee, $25 credit-check fee, first month rent and one month security. The listing advertises $2,446/month. No building number was supplied."
    },
    {
        "post_id": "7993450986",
        "posted": "10 days ago; updated 3 days ago",
        "location": "123 Washington St, New York, NY",
        "precision": "Supplied address",
        "coordinates": [-74.0133, 40.7097],
        "Title": "Boldly Gorgeous One Bedroom Apartment",
        "Neighborhood": "Financial District, Manhattan",
        "Street Address": "123 Washington St #44H, New York, NY (as stated)",
        "No of Beds": "1 entire apartment in body; private room in metadata",
        "No of Baths": "1 bathroom described; private/shared status unclear",
        "Price/Month": "2300",
        "Advertised Price": "",
        "Utilities/Amenities": "Furnished per metadata; south-facing views; Miele/Sub-Zero appliances; combo washer/dryer in unit per body; laundry in building per metadata; concierge, lounge, gym, cinema, spa and rooftop; pets allowed, off-street parking, wheelchair accessibility and A/C per metadata; no smoking",
        "Access to Subway": "Not stated",
        "Date Available": "Not stated",
        "Square Footage": "Not stated",
        "Security Deposit": "Not stated",
        "Broker": "Not stated",
        "Broker's Fee": "Not stated",
        "Description": "Post advertises a one-bedroom unit #44H at 123 Washington Street in the Financial District for $2,300/month. The body describes a whole apartment with kitchen, bathroom, south-facing harbor views, Miele and Sub-Zero appliances, and an in-unit combo washer/dryer; metadata instead classifies it as a private room and lists laundry in the building. Building amenities described include concierge, lounge, fitness center, cinema, spa and rooftop. Pets, parking, wheelchair accessibility and air conditioning appear in metadata. Confirm whether the offer is for the entire apartment or a room, the actual laundry setup, lease terms and total charges."
    },
    {
        "post_id": "7989185088",
        "posted": "17 days ago; updated 9 days ago",
        "location": "Upper West Side (neighborhood only)",
        "precision": "Approximate area",
        "coordinates": [-73.9765, 40.7865],
        "Title": "Furnished bedroom for a single person",
        "Neighborhood": "Upper West Side, Manhattan",
        "Street Address": "Not stated; Upper West Side only",
        "No of Beds": "1 private room; apartment total not stated",
        "No of Baths": "Shared (as stated)",
        "Price/Month": "2600",
        "Advertised Price": "",
        "Utilities/Amenities": "Furnished bedroom with private terrace and skyline views; penthouse; doorman, gym, lounge and laundry in building; A/C; no parking or smoking",
        "Access to Subway": "Not stated; post says two blocks from Central Park",
        "Date Available": "Nov 15–Dec 15 (year not stated); metadata also says available now",
        "Square Footage": "Not stated",
        "Security Deposit": "Not stated",
        "Broker": "Not stated",
        "Broker's Fee": "Not stated",
        "Description": "Furnished private bedroom for one person in an Upper West Side penthouse, with its own terrace and skyline views. Bathroom is shared. The post describes a doorman building with gym, lounge and laundry, near Central Park, the Met, Guggenheim and Lincoln Center. It gives a November 15 to December 15 stay but does not state the year; metadata also says available now. The building address was not supplied."
    },
]

def main():
    with CANONICAL.open(newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        fields = list(reader.fieldnames)
        old_rows = list(reader)
    for field in EXTRA_FIELDS:
        if field not in fields:
            fields.append(field)
    def matches(item, row):
        source = row.get("Listing Source", "")
        if item["post_id"] not in source:
            return False
        option = item.get("option")
        if not option:
            return True
        return f"option {option}" in source or (option == "bedroom 1" and "option bedroom" not in source)

    existing_indexes = {
        (item["post_id"], item.get("option")): next((index for index, row in enumerate(old_rows) if matches(item, row)), None)
        for item in NEW
    }
    new_rows = []
    for item in NEW:
        row = {field: item.get(field, "") for field in fields}
        option = f'; option {item["option"]}' if item.get("option") else ""
        row["Listing Source"] = f'Craigslist rooms & shares (user-provided post {item["post_id"]}{option}; posted {item["posted"]})'
        index = existing_indexes[(item["post_id"], item.get("option"))]
        if index is None:
            new_rows.append(row)
        else:
            old_rows[index] = row
    rows = old_rows + new_rows
    temp = CANONICAL.with_suffix(".csv.tmp")
    with temp.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    temp.replace(CANONICAL)
    for copy in CSV_COPIES:
        shutil.copyfile(CANONICAL, copy)

    data = json.loads(LISTINGS.read_text())
    original = data["listings"]
    if len(original) > len(rows):
        raise ValueError("Listing JSON contains more entries than the canonical CSV")
    locations = data["locations"]
    location_keys = {location["key"] for location in locations}
    for item in NEW:
        if item["location"] in location_keys:
            continue
        locations.append({
            "key": item["location"],
            "precision": item["precision"],
            "longitude": item["coordinates"][0],
            "latitude": item["coordinates"][1],
            "geocode_source": "Manual approximate map placement from the user-supplied address or area; exact building coordinates were not verified."
        })
        location_keys.add(item["location"])
    old_location_keys = [row["locationKey"] for row in original]
    lookup = {item["post_id"]: item["location"] for item in NEW}
    updated = []
    for index, row in enumerate(rows):
        record = dict(row)
        record["id"] = str(index + 1)
        if index < len(old_location_keys):
            record["locationKey"] = old_location_keys[index]
        else:
            post_id = next((pid for pid in lookup if pid in row["Listing Source"]), None)
            if not post_id:
                raise ValueError(f"New row {index + 1} lacks a known Craigslist post ID")
            record["locationKey"] = lookup[post_id]
        updated.append(record)
    LISTINGS.write_text(json.dumps({"listings": updated, "locations": locations}, indent=2, ensure_ascii=False) + "\n")
    LOCATIONS.write_text(json.dumps({
        "type": "FeatureCollection",
        "features": [{"type": "Feature", "geometry": {"type": "Point", "coordinates": [loc["longitude"], loc["latitude"]]}, "properties": loc} for loc in locations if "longitude" in loc]
    }, indent=2, ensure_ascii=False) + "\n")
    package = ROOT.parent / "apartment-map.zip"
    files = ["index.html", "style.css", "app.js", "README.md", "LICENSE", "data/listings.json", "data/buildings.geojson", "data/apartments.geojson", "data/apartment_search_2026.csv"]
    with ZipFile(package, "w", ZIP_DEFLATED, compresslevel=9) as archive:
        for relative in files:
            archive.write(ROOT / relative, arcname="apartment-map/" + relative)
    print(f"Added {len(new_rows)} listings; {len(updated)} total listings; {len(locations)} locations")

if __name__ == "__main__":
    main()
