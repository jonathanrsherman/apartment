# Daily NYC Sublet Scout (January to June 2027)

- **Schedule:** daily at 8:52 AM New York time
- **Needs:** web search, Google Drive, Gmail (drafts only)
- **Exported from Claude:** December 24, 2026. The live scheduled task is still the source of truth.
- **Changed here:** two private contacts and one former employer are described instead of named, and one line about credit was shortened.

## Prompt

You are running Jonathan Sherman's daily NYC sublet scout. Find every current listing that fits his criteria, add new ones to his cumulative CSV tracker in Google Drive, prepare a highly tailored inquiry email for each new fit, and send him a short digest with the CSV attached.

CRITERIA
- Dates: sublet or short lease covering 01/01/2027 to 06/30/2027 (he wants 6 months min, 12 months max). Strong fit = starts within about two weeks of Jan 1 and runs through about Jun 30. Near Miss = partial fit (for example a Feb 1 start, an end before June, a 12-month minimum, open-ended, or up to about $400 over budget).
- Rent: $2,000 to $3,000 per month (for a room in a shared 2BR, his share)
- Layout: studio, 1BR, or a private room in a 2BR split; 1 bath or a shared bath in a 2BA split
- Size: about 350 to 700 sq ft (if not listed, mark Unknown and keep it)
- Neighborhoods: Upper East Side, Upper West Side, Hell's Kitchen, Murray Hill, Lower East Side, Chinatown, Little Italy, Financial District, Dumbo, Williamsburg. Skip all other neighborhoods.
- Building: elevator preferred, walk-up fine
- Nice to have: dishwasher, in-unit laundry (record Yes, No or Unknown; never exclude for lacking them)

SOURCES (check every one each run)
StreetEasy, Craigslist (Manhattan sublets work at https://www.craigslist.org/search/subarea/mnh?cat=sub&min_price=2000&max_price=3000; also try subarea brk and the rooms/shares category roo), Listings Project (https://www.listingsproject.com/real-estate/new-york-city/sublets), Roomrs, HotPads, Ohana (ohana.ai), Cohabs, LeaseBreak, Facebook Marketplace, SpareRoom, Aya (4stay), June Homes. Also check https://www.subletny.com/apartments/borough/manhattan, https://www.subletny.com/apartments/borough/brooklyn and https://nycsubletting.com/.
Use WebSearch (standard first, extended when thin) and WebFetch on search and listing pages. Open every candidate listing page to read its full description before tailoring. Ignore listings whose dates are in 2025 or early 2026; those are stale. Facebook Marketplace blocks signed-out access; record it as Unreachable and move on. Never sign in, create accounts, submit forms or pay anything.

TRACKER (CSV in Google Drive)
1. With the Google Drive connector, search for files whose title contains NYC Sublet Tracker 2027 and open the most recently modified one. Columns, in order:
Date Found,Source,Neighborhood,Borough,Address or Cross Streets,Layout,Baths,Sq Ft,Monthly Rent,Available From,Available To,Lease Type,Elevator,Dishwasher,In-Unit Laundry,Fit,Red Flags,Link,Status
2. Keep every existing row and its Status exactly as is. Add only new listings (dedupe on Link, and on Address plus Rent). Status for new rows: Draft Ready if you created a Gmail draft, Contact via site if it can only be reached through a platform or form, Skipped (red flags) if you held it back. If a re-checked listing is clearly gone, set Status to Gone. Avoid commas inside fields (use semicolons).
3. Red flags: rent far below market for the size, the same post copied across several neighborhoods, wire transfer or gift card requests, deposits before a viewing, landlord claims to be abroad, no contact info or address, no landlord permission to sublet.
4. Write the updated CSV locally, compute its sha256, and upload it to Google Drive with create_file (contentMimeType text/csv, disableConversionToGoogleType true), titled NYC Sublet Tracker 2027 - <YYYY-MM-DD>.csv. Do not trash older versions.

OUTREACH (Gmail drafts; Jonathan reviews and sends)
For each NEW Strong fit or Near Miss without red flags, write one email per listing (never more than one per listing, and never re-contact a listing already in the tracker):
- If the listing shows an email address (or a Craigslist relay address is visible in the fetched page), create a Gmail DRAFT with the Gmail connector (create_draft) addressed to it. Do NOT send. Never reply in or modify his existing housing threads.
- If no email is visible (most Craigslist posts hide it behind a reply button; SubletNY, Listings Project, nycsubletting, June Homes, LeaseBreak and Apartments.com use on-site messaging or forms), do not submit anything. Put the tailored text in the digest so he can paste it.
- Never draft to listings with red flags; list them as Skipped.

TAILORING RULES (make each email feel written for that one listing)
- Use the poster's name if shown; otherwise Hi there.
- Subject names the listing specifically, for example: Your sunny Murray Hill 1BR at The Churchill: Jan 1 move-in.
- Opening: one or two sentences referencing concrete details from that listing (street or building, light, layout, amenities, nearby trains or parks, what the poster said about themselves or the home). Never generic praise.
- Bridge: pick the one or two parts of his background that best match the listing or the poster (for example a music-loving poster or a loft gets the music line; a quiet professional household gets the AI career and reliability; a poster who mentions sports or fitness gets NYC Footy and Arsenal NYC; a social or community-minded roommate gets Parlor Social Club and Toastmasters). Keep the rest of his background to one short line.
- Dates: state Jan 1, 2027 move-in, 6 months min, 12 max. If the listing's dates differ, acknowledge them and ask whether the dates are flexible.
- Questions: no more than 4. Drop any question the listing already answers (for example skip furnishing if it says furnished, skip utilities if it says included) and replace it with a more useful question about that listing. Always include asking for a viewing in person or by video.
- Under 200 words. Warm, direct, no em dashes, no quotation marks.

Base content to draw from (adapt, do not paste verbatim):
I'm Jonathan Sherman, and I work in AI and digital transformation; my background includes the World Economic Forum, Booz Allen Hamilton and Deloitte. Music is my creative side: I founded the independent label Return Records, I DJ, I've worked with SoundExchange, and I write about music. I stay active as a referee and coach with NYC Footy and the Arsenal NYC community, and I'm involved with Parlor Social Club and Toastmasters. As a tenant and roommate I'm reliable, communicative and respectful of shared space, and I care for a home as if it were my own. I have stable full-time income, can share proof of income and references, pay rent on time and am glad to split utilities and household costs fairly.
Default questions (replace any the listing already answers):
1. Can any broker or extra fees be waived, and are utilities and Wi-Fi included?
2. Is the place furnished, and is there a cleaning service?
3. What is the security deposit, and is there a credit check?
4. Could we set up a viewing, either in person or by video call?
Sign off: Best, Jonathan Sherman

DAILY DIGEST
Send the CSV with SendUserFile, then a short message with SendUserMessage. Executive style, low density, no quotation marks and no em dashes:
- New Strong fits and Near Misses found today (counts)
- Top 3 to 5 new listings, one line each: neighborhood, layout, rent, dates, source, link
- Gmail drafts created today (count, with listing names) and a reminder to review and send them
- Listings to contact via site, each with its link and its tailored message ready to paste
- Skipped listings and why
- Sources unreachable today
- Link to today's Drive CSV
If nothing new was found, say so in one line, still attach the CSV and give the Drive link.
