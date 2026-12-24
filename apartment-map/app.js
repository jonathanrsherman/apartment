'use strict';
const $ = selector => document.querySelector(selector);
const escapeHtml = value => String(value ?? '').replace(/[&<>"']/g, char => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[char]));
const colors = {'Supplied address':'#1574ad','Inferred address':'#7959a6','Approximate area':'#d68a30'};
const priceOf = listing => { const raw = listing['Estimated All-in Monthly'] || listing['Price/Month']; const n = Number(raw); return Number.isFinite(n) && String(raw).trim() !== '' ? n : null; };
const currency = amount => amount === null ? 'Price not stated' : new Intl.NumberFormat('en-US',{style:'currency',currency:'USD',maximumFractionDigits:2}).format(amount);
const displayPrice = listing => priceOf(listing) === null ? (listing['Advertised Price'] || 'Price not stated') : currency(priceOf(listing));
let data, contacts = [], viewer, selected = null, visible = [], topdown = false;
let localBuildings = null, ionBuildings = null;
let streetLayer = null, aerialLayer = null, basemapMode = 'street';
const markers = new Map();
const outreachStorageKey = 'apartmentAtlasOutreachV1';
let outreach = {}, activeContactId = null;

function locationName(key) { return key.replace(', New York, NY', ''); }
function sourceName(listing) { return String(listing['Listing Source'] || '').split(/[ (]/)[0]; }
function safeExternalUrl(value) { try { const url = new URL(value); return ['http:','https:'].includes(url.protocol) ? url.href : ''; } catch { return ''; } }
function listingAccess(listing) {
  const direct = safeExternalUrl(listing['Source URL']);
  if (direct) return {url:direct, label: sourceName(listing) === 'Roomrs' ? 'Open apartment page' : sourceName(listing) === 'SharedEasy' ? 'Open home page' : 'Open posting', direct:true};
  if (sourceName(listing) === 'Craigslist') {
    const postId = String(listing['Listing Source']).match(/post (\d+)/)?.[1] || '';
    const specialQueries = {'7991630997':'Two Bedrooms Available in a Beautifully Arranged 3-Bedroom Apartment','7995407289':'WANT GUY TO SHARE APARTMENT'};
    const url = new URL('https://www.craigslist.org/search/area/newyork');
    url.searchParams.set('cat','roo');
    url.searchParams.set('query',specialQueries[postId] || listing.Title);
    return {url:url.href,label:'Search Craigslist',direct:false,postId};
  }
  return {url:'',label:'',direct:false};
}
function loadOutreach() {
  try {
    const saved = JSON.parse(localStorage.getItem(outreachStorageKey) || '{}');
    outreach = saved && typeof saved === 'object' && !Array.isArray(saved) ? saved : {};
  } catch { outreach = {}; }
}
function persistOutreach() {
  try { localStorage.setItem(outreachStorageKey, JSON.stringify(outreach)); return true; }
  catch { $('#outreach-status').textContent = 'Browser storage is unavailable. Export the outreach CSV to keep a copy.'; return false; }
}
function messageTemplate(record, kind) {
  const reference = record['Craigslist Post ID'] ? ` (post ${record['Craigslist Post ID']})` : '';
  const subject = `${kind === 'followup' ? 'Following up: ' : kind === 'tour' ? 'Tour request: ' : 'Inquiry: '}${record.Title}${reference}`;
  const opening = `Hello,\n\nI'm interested in ${record.Title} in ${record.Neighborhood}${reference}.`;
  const request = kind === 'tour'
    ? 'Is the room or apartment still available? I would like to arrange a tour. Please let me know what times work for you and whether a virtual tour is possible.'
    : kind === 'followup'
      ? 'I wanted to follow up on my earlier inquiry. Is it still available, and would it be possible to schedule a viewing?'
      : 'Is it still available? Could you confirm the total monthly cost including utilities and internet, the lease term, any deposit or application fee, whether a dishwasher is included, and the next step for a viewing?';
  return {subject, body:`${opening}\n\n${request}\n\nThank you,\nJonathan`};
}
function outreachLabel(entry) {
  if (entry?.status === 'sent') return 'Marked sent';
  if (entry?.subject || entry?.body || entry?.email) return 'Draft saved';
  return '';
}
function saveComposer(announce = true) {
  if (!activeContactId) return false;
  const previous = outreach[activeContactId] || {};
  const changed = previous.subject !== $('#outreach-subject').value.trim() || previous.body !== $('#outreach-body').value || previous.email !== $('#outreach-email').value.trim();
  outreach[activeContactId] = {
    ...previous,
    template:$('#outreach-template').value,
    email:$('#outreach-email').value.trim(),
    subject:$('#outreach-subject').value.trim(),
    body:$('#outreach-body').value,
    updatedAt:new Date().toISOString()
  };
  if (changed) { delete outreach[activeContactId].status; delete outreach[activeContactId].sentAt; }
  const saved = persistOutreach();
  if (announce && saved) { $('#outreach-status').textContent = 'Draft saved in this browser. Export the outreach CSV for a separate copy.'; renderContacts(); }
  return saved;
}
function openComposer(id) {
  const record = contacts.find(item => item['Listing ID'] === id);
  if (!record) return;
  activeContactId = id;
  const saved = outreach[id] || {};
  const template = saved.template || 'initial';
  const generated = messageTemplate(record, template);
  $('#outreach-title').textContent = record.Title;
  $('#outreach-route').textContent = `${record.Neighborhood} · ${record['Contact Route']}${record['Craigslist Post ID'] ? ` · Post ${record['Craigslist Post ID']}` : ''}`;
  $('#outreach-template').value = template;
  $('#outreach-email').value = saved.email || record.Email || '';
  $('#outreach-subject').value = saved.subject || generated.subject;
  $('#outreach-body').value = saved.body || generated.body;
  const source = safeExternalUrl(record['Direct Listing URL']) || safeExternalUrl(record['Provider URL']);
  $('#outreach-source').href = source || '#';
  $('#outreach-source').hidden = !source;
  $('#outreach-source').textContent = record['Direct Listing URL'] ? 'Open posting to reply ↗' : source.includes('craigslist.org/search/') ? 'Search Craigslist; confirm post ID ↗' : 'Open provider to reply ↗';
  $('#outreach-status').textContent = saved.status === 'sent' ? `Marked sent ${saved.sentAt ? new Date(saved.sentAt).toLocaleDateString() : ''}.` : saved.updatedAt ? 'Saved draft loaded.' : 'Review the message before using the source reply or your email app.';
  $('#outreach-composer').hidden = false;
  $('#outreach-composer').scrollIntoView({behavior:'smooth',block:'start'});
  $('#outreach-body').focus({preventScroll:true});
}
async function copyComposer() {
  if (!activeContactId) return;
  saveComposer(false);
  const message = `Subject: ${$('#outreach-subject').value.trim()}\n\n${$('#outreach-body').value}`;
  try { await navigator.clipboard.writeText(message); $('#outreach-status').textContent = 'Message copied. Paste it into the listing’s reply form.'; }
  catch { window.prompt('Copy this message:', message); $('#outreach-status').textContent = 'Message ready to copy.'; }
}
function openEmailDraft() {
  if (!activeContactId) return;
  const email = $('#outreach-email').value.trim();
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
    $('#outreach-status').textContent = 'Add a valid recipient email, or copy the message and use the source reply form.';
    $('#outreach-email').focus();
    return;
  }
  saveComposer(false);
  const subject = encodeURIComponent($('#outreach-subject').value.trim());
  const body = encodeURIComponent($('#outreach-body').value);
  window.location.href = `mailto:${email}?subject=${subject}&body=${body}`;
  $('#outreach-status').textContent = 'Email draft opened. Review it and press Send in your email app.';
}
function markOutreachSent() {
  if (!activeContactId) return;
  saveComposer(false);
  outreach[activeContactId].status = 'sent';
  outreach[activeContactId].sentAt = new Date().toISOString();
  persistOutreach();
  $('#outreach-status').textContent = 'Marked sent. This records your action; the dashboard did not send the message.';
  renderContacts();
}
function exportOutreach() {
  const columns = ['Listing ID','Title','Neighborhood','Contact or Provider','Recipient Email','Outreach Status','Subject','Message','Updated At','Marked Sent At','Direct Listing URL','Provider URL'];
  const rows = contacts.map(record => {
    const draft = outreach[record['Listing ID']] || {};
    return [record['Listing ID'],record.Title,record.Neighborhood,record['Contact or Provider'],draft.email || record.Email || '',outreachLabel(draft),draft.subject || '',draft.body || '',draft.updatedAt || '',draft.sentAt || '',record['Direct Listing URL'],record['Provider URL']];
  });
  const cell = value => { const raw = String(value ?? ''); const safe = /^[=+\-@]/.test(raw) ? `'${raw}` : raw; return `"${safe.replace(/"/g,'""')}"`; };
  const csv = '\ufeff' + [columns,...rows].map(row => row.map(cell).join(',')).join('\r\n') + '\r\n';
  const url = URL.createObjectURL(new Blob([csv],{type:'text/csv;charset=utf-8'}));
  const link = document.createElement('a');
  link.href = url;
  link.download = 'apartment_outreach_2026.csv';
  document.body.appendChild(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
  $('#contact-copy-status').textContent = 'Outreach CSV downloaded.';
}
function renderContacts() {
  const query = $('#contact-search').value.trim().toLowerCase();
  const found = contacts.filter(record => !query || Object.values(record).join(' ').toLowerCase().includes(query));
  $('#contact-summary').textContent = `${found.length} of ${contacts.length} opportunities · ${contacts.filter(record => record['Direct Listing URL']).length} direct pages · ${contacts.filter(record => !record['Direct Listing URL']).length} source searches · ${Object.values(outreach).filter(entry => entry?.status === 'sent').length} marked sent`;
  $('#contact-results').innerHTML = found.map(record => {
    const direct = safeExternalUrl(record['Direct Listing URL']);
    const provider = safeExternalUrl(record['Provider URL']);
    const link = direct || provider;
    const price = Number(record['Price/Month']);
    return `<article class="contact-card"><div class="contact-card-top"><span class="contact-source">${escapeHtml(sourceName({'Listing Source':record['Listing Source']}))}</span><span class="contact-price">${record['Price/Month'] && Number.isFinite(price) ? escapeHtml(currency(price)) + ' / month' : 'Monthly price unstated'}</span></div><h2>${escapeHtml(record.Title)}</h2><p class="contact-area">${escapeHtml(record.Neighborhood)}${record['Craigslist Post ID'] ? ` · Post ${escapeHtml(record['Craigslist Post ID'])}` : ''}</p>${outreachLabel(outreach[record['Listing ID']]) ? `<span class="contact-draft">${escapeHtml(outreachLabel(outreach[record['Listing ID']]))}</span>` : ''}<dl><dt>Contact</dt><dd>${escapeHtml(record['Contact or Provider'])}</dd><dt>Route</dt><dd>${escapeHtml(record['Contact Route'])}</dd><dt>Email</dt><dd>${record.Email ? `<a href="mailto:${escapeHtml(record.Email)}">${escapeHtml(record.Email)}</a>` : 'Not supplied'}</dd>${record['Contact Detail'] ? `<dt>Detail</dt><dd>${escapeHtml(record['Contact Detail'])}</dd>` : ''}</dl><div class="contact-actions">${link ? `<a href="${escapeHtml(link)}" target="_blank" rel="noopener noreferrer">${direct ? 'Open source page' : provider.includes('craigslist.org/search/') ? 'Search Craigslist' : 'Open provider'} ↗</a>` : ''}<button type="button" data-compose-contact="${escapeHtml(record['Listing ID'])}">Compose message</button><button type="button" data-copy-contact="${escapeHtml(record['Listing ID'])}">Copy inquiry</button></div></article>`;
  }).join('') || '<div class="empty"><strong>No contacts match</strong>Try another title, neighborhood, contact, or post ID.</div>';
  $('#contact-results').querySelectorAll('[data-copy-contact]').forEach(button => button.addEventListener('click', () => copyInquiry(button.dataset.copyContact)));
  $('#contact-results').querySelectorAll('[data-compose-contact]').forEach(button => button.addEventListener('click', () => openComposer(button.dataset.composeContact)));
}
async function copyInquiry(id) {
  const record = contacts.find(item => item['Listing ID'] === id);
  if (!record) return;
  const reference = record['Craigslist Post ID'] ? ` (post ${record['Craigslist Post ID']})` : '';
  const message = `Subject: Inquiry about ${record.Title}${reference}\n\nHello,\n\nI'm interested in ${record.Title} in ${record.Neighborhood}. Is it still available? Could you confirm the monthly total, utilities and internet, lease term, deposit, application requirements, and how to arrange a viewing?\n\nThank you.`;
  try { await navigator.clipboard.writeText(message); $('#contact-copy-status').textContent = `Inquiry copied for ${record.Title}.`; }
  catch { window.prompt('Copy this inquiry:', message); $('#contact-copy-status').textContent = 'Inquiry ready to copy.'; }
}
function matchesOptions(listing) {
  if ($('#source').value && sourceName(listing) !== $('#source').value) return false;
  if ($('#type').value && listing['Listing Type'] !== $('#type').value) return false;
  if ($('#dishwasher').value && !listing.Dishwasher?.startsWith('Yes')) return false;
  if ($('#deposit').value && !listing['Security Deposit']?.includes('Deposit-free program')) return false;
  if ($('#credit').value && !listing['Credit Check']?.includes('no U.S. credit history')) return false;
  if ($('#lease').value && !listing['Lease Term']?.includes('12-month')) return false;
  if ($('#utilities').value && !listing['Utilities & Internet']?.startsWith('Included')) return false;
  if ($('#laundry').value && !listing.Laundry?.includes('in unit')) return false;
  return true;
}
function filteredGroups() {
  const query = $('#search').value.trim().toLowerCase();
  const hood = $('#hood').value;
  const min = Number($('#min-price').value);
  const max = Number($('#price').value);
  visible = data.listings.filter(listing => {
    const price = priceOf(listing);
    return matchesOptions(listing)
      && (!query || Object.values(listing).join(' ').toLowerCase().includes(query))
      && (!hood || listing.Neighborhood === hood)
      && (min === 0 || (price !== null && price >= min))
      && (max === 99999 || (price !== null && price <= max))
      && ($('#related').checked || !listing['Listing Source'].includes('related-property'))
      && ($('#occupied').checked || !listing['Date Available'].startsWith('Occupied'));
  });
  const groups = data.locations.map(location => ({...location, rooms: visible.filter(listing => listing.locationKey === location.key)})).filter(location => location.rooms.length);
  const minRent = location => Math.min(...location.rooms.map(priceOf).filter(price => price !== null));
  if ($('#sort').value === 'rent') groups.sort((a,b) => minRent(a) - minRent(b) || a.key.localeCompare(b.key));
  if ($('#sort').value === 'name') groups.sort((a,b) => a.key.localeCompare(b.key));
  return groups;
}
function render() {
  if (!data) return;
  const groups = filteredGroups();
  $('#total').textContent = `${data.listings.length} entries`;
  $('#count').textContent = `${groups.length} locations · ${visible.length} entries`;
  $('#results').innerHTML = groups.map(location => {
    const prices = location.rooms.map(priceOf).filter(price => price !== null);
    const from = prices.length ? Math.min(...prices) : null;
    const featured = location.rooms.find(room => priceOf(room) === from) || location.rooms[0];
    const precisionClass = location.precision === 'Supplied address' ? 'supplied' : location.precision === 'Inferred address' ? 'inferred' : 'approx';
    const beds = String(featured['No of Beds'] || '');
    const baths = String(featured['No of Baths'] || '');
    const facts = [
      beds && (/entire apartment.*private room|private room.*entire apartment/i.test(beds) ? 'Room/unit unclear' : /2 private rooms/i.test(beds) ? '2 rooms offered' : /private room/i.test(beds) ? 'Private room' : /^\d+$/.test(beds) ? `${beds} ${beds === '1' ? 'bed' : 'beds'}` : beds),
      baths && (/metadata/i.test(baths) ? 'Bath details vary' : /shared|no private/i.test(baths) ? 'Shared bath' : /^\d+$/.test(baths) ? `${baths} ${baths === '1' ? 'bath' : 'baths'}` : baths),
      featured['Square Footage'] && /^\d+(?:\.\d+)?$/.test(String(featured['Square Footage']).trim()) && `${Number(featured['Square Footage']).toLocaleString()} ft²`
    ].filter(Boolean);
    const access = listingAccess(featured);
    return `<div class="place-wrap"><button class="place ${selected === location.key ? 'active' : ''}" type="button" data-key="${escapeHtml(location.key)}" aria-label="View ${escapeHtml(locationName(location.key))}"><span class="place-type">${escapeHtml(sourceName(featured))} · ${escapeHtml(featured.Neighborhood)} · ${escapeHtml(featured['Screening Status'] || 'Availability unverified')}</span><span class="place-top"><span class="place-name">${escapeHtml(locationName(location.key))}</span><span class="place-price">${escapeHtml(from === null ? displayPrice(featured) : currency(from))}<small>${featured['Estimated All-in Monthly'] ? 'est. with deposit-free fee' : from === null ? 'monthly rate unstated' : '/ month'}</small></span></span><span class="place-title">${escapeHtml(featured.Title)}</span><span class="place-facts">${facts.map(fact => `<span>${escapeHtml(fact)}</span>`).join('')}</span><span class="place-meta"><i class="${precisionClass}"></i>${escapeHtml(location.precision)}<b>${location.rooms.length} ${location.rooms.length === 1 ? 'listing' : 'listings'} here</b></span></button>${access.url ? `<a class="place-open" href="${escapeHtml(access.url)}" target="_blank" rel="noopener noreferrer">${escapeHtml(access.label)} ↗</a>` : ''}</div>`;
  }).join('') || '<div class="empty"><strong>No matching locations</strong>Try a broader search or clear the filters.</div>';
  $('#results').querySelectorAll('.place').forEach(button => button.addEventListener('click', () => select(button.dataset.key)));
  for (const [key, entity] of markers) {
    const group = groups.find(location => location.key === key);
    entity.show = Boolean(group);
    if (group) entity.label.text = String(group.rooms.length);
  }
  if (selected && groups.some(location => location.key === selected)) showDetails(selected);
  else { selected = null; $('#detail').hidden = true; }
}
function showDetails(key) {
  const location = data.locations.find(item => item.key === key);
  const rooms = visible.filter(listing => listing.locationKey === key);
  if (!location || !rooms.length) return;
  const precisionClass = location.precision === 'Supplied address' ? 'supplied' : location.precision === 'Inferred address' ? 'inferred' : 'approx';
  const caution = location.precision === 'Inferred address' ? 'Street number inferred from room IDs or image filenames; confirm it with the provider.' : location.precision === 'Approximate area' ? 'Area reference only; the marker is not an apartment location.' : 'Address supplied in the listing.';
  $('#detail').innerHTML = `<div class="detail-head"><button class="detail-close" type="button" aria-label="Close location details">×</button><p class="detail-kicker">Rental listings</p><h2>${escapeHtml(locationName(location.key))}</h2><p class="detail-neighborhood">${escapeHtml(rooms[0].Neighborhood)}</p></div><div class="precision-note"><i class="${precisionClass}"></i><strong>${escapeHtml(location.precision)}</strong> · ${escapeHtml(caution)}<br>${escapeHtml(location.geocode_source || '')}</div><div class="detail-body"><p class="detail-count">${rooms.length} ${rooms.length === 1 ? 'listing' : 'listings'} at this location</p>${rooms.map(listing => `<section class="room"><h3 class="room-title">${escapeHtml(listing.Title)}</h3><div class="room-rent">${escapeHtml(displayPrice(listing))}<small>${listing['Estimated All-in Monthly'] ? ' / month estimated, including 10% deposit-free fee' : ' / month'}</small></div><p class="room-date"><strong>Status:</strong> ${escapeHtml(listing['Screening Status'] || 'Availability unverified')} · <strong>Checked:</strong> ${escapeHtml(listing['Checked On'] || 'Not checked')}<br><strong>Available:</strong> ${escapeHtml(listing['Date Available'])}</p>${(() => { const access = listingAccess(listing); return access.url ? `<a class="source-link" href="${escapeHtml(access.url)}" target="_blank" rel="noopener noreferrer">${escapeHtml(access.label)} ↗</a>${access.postId ? `<span class="source-note">Confirm post ${escapeHtml(access.postId)} in the results.</span>` : ''}` : ''; })()}<details><summary>See all listing details</summary><dl>${Object.entries(listing).filter(([field]) => !['id','locationKey','Title','Price/Month','Date Available','Screening Status','Checked On','Source URL'].includes(field)).map(([field,value]) => `<dt>${escapeHtml(field)}</dt><dd>${escapeHtml(value)}</dd>`).join('')}</dl></details></section>`).join('')}</div>`;
  $('#detail').hidden = false;
  $('#detail .detail-close').addEventListener('click', () => { selected = null; $('#detail').hidden = true; render(); });
}
function select(key) {
  selected = key;
  render();
  const location = data.locations.find(item => item.key === key);
  if (viewer && location?.longitude) viewer.camera.flyTo({destination: Cesium.Cartesian3.fromDegrees(location.longitude, location.latitude - .0035, 650), orientation:{heading:0,pitch:Cesium.Math.toRadians(-53),roll:0},duration:1.1});
  if (matchMedia('(max-width: 680px)').matches) $('#detail').scrollTop = 0;
}
function home() {
  if (!viewer) return;
  viewer.camera.flyTo({destination:Cesium.Cartesian3.fromDegrees(-73.988,40.742,14500),orientation:{heading:0,pitch:Cesium.Math.toRadians(topdown ? -90 : -72),roll:0},duration:1.1});
}
function navigateView(view) {
  const workspace = $('.workspace');
  workspace.dataset.view = view;
  const showingContacts = view === 'contacts';
  workspace.hidden = showingContacts;
  $('.searchbar').hidden = showingContacts;
  $('#contacts').hidden = !showingContacts;
  document.querySelectorAll('.primary-nav a').forEach(link => {
    const active = link.dataset.view === view;
    link.classList.toggle('nav-active', active);
    if (active) link.setAttribute('aria-current', 'page');
    else link.removeAttribute('aria-current');
  });
  if (view === 'shortlist' || view === 'rentals') {
    $('#results').scrollTop = 0;
  }
  const target = view === 'contacts' ? $('#contacts') : view === 'map' ? $('#map') : view === 'shortlist' ? $('.sidebar') : $('#top');
  if (matchMedia('(max-width: 800px)').matches) target.scrollIntoView({behavior:'smooth',block:'start'});
  if (view !== 'rentals') target.focus({preventScroll:true});
  if (viewer) requestAnimationFrame(() => viewer.resize());
}
function initNavigation() {
  const requested = new URLSearchParams(location.search).get('view');
  const view = ['rentals','map','shortlist','contacts'].includes(requested) ? requested
    : location.hash === '#map' ? 'map'
    : location.hash === '#results' ? 'shortlist'
    : location.hash === '#contacts' ? 'contacts' : 'rentals';
  navigateView(view);
}
function setView() {
  topdown = !topdown;
  $('#view').textContent = topdown ? 'Perspective' : 'Top-down';
  home();
}
async function setBasemap(mode) {
  if (!viewer) return;
  if (mode === 'aerial') {
    if (!aerialLayer) {
      const provider = await Cesium.ArcGisMapServerImageryProvider.fromUrl('https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer');
      aerialLayer = viewer.imageryLayers.addImageryProvider(provider);
    }
    aerialLayer.show = true;
    streetLayer.show = false;
    basemapMode = 'aerial';
    $('#basemap').textContent = 'Street map';
    $('#basemap').setAttribute('aria-label','Switch to street map');
  } else {
    streetLayer.show = true;
    if (aerialLayer) aerialLayer.show = false;
    basemapMode = 'street';
    $('#basemap').textContent = 'Aerial map';
    $('#basemap').setAttribute('aria-label','Switch to aerial map');
  }
  if ((localBuildings || ionBuildings) && !localBuildings?.show && !ionBuildings?.show) {
    $('#status').textContent = `Building models hidden · ${basemapMode === 'aerial' ? 'Aerial imagery' : 'Street map'} remains visible`;
  }
}
function showBuildingPanel(show) {
  $('#building-panel').hidden = !show;
  $('#building-source').setAttribute('aria-expanded', String(show));
  if (show) $('#ion-token').focus();
}
async function loadLocalBuildings() {
  if (!localBuildings) {
    $('#status').textContent = 'Loading bundled building shapes…';
    const buildings = await Cesium.GeoJsonDataSource.load('data/buildings.geojson',{stroke:Cesium.Color.TRANSPARENT,fill:Cesium.Color.fromCssColorString('#b8cbd7'),clampToGround:false});
    let count = 0;
    for (const entity of buildings.entities.values) {
      if (!entity.polygon) continue;
      const feet = Number(entity.properties?.HEIGHTROOF?.getValue());
      entity.polygon.height = 0;
      entity.polygon.extrudedHeight = Number.isFinite(feet) && feet > 0 ? feet * .3048 : 0;
      entity.polygon.outline = false;
      entity.polygon.material = Cesium.Color.fromCssColorString('#b8cbd7');
      count++;
    }
    await viewer.dataSources.add(buildings);
    viewer.cesiumWidget.creditDisplay.addStaticCredit(new Cesium.Credit('Building footprints: NYC / ArcGIS. Geocoding: US Census.'));
    localBuildings = buildings;
  }
  localBuildings.show = true;
  if (ionBuildings) ionBuildings.show = false;
  $('#status').textContent = 'Bundled building shapes · Locations are not rooftop-verified';
}
async function loadIonBuildings(token) {
  if (!token) throw Error('A Cesium ion access token is required.');
  $('#status').textContent = 'Connecting to Cesium ion NYC buildings…';
  const resource = await Cesium.IonResource.fromAssetId(75343,{accessToken:token});
  const tileset = await Cesium.Cesium3DTileset.fromUrl(resource,{maximumScreenSpaceError:20});
  tileset.style = new Cesium.Cesium3DTileStyle({color:'color("#b7cbd2")'});
  viewer.scene.primitives.add(tileset);
  if (ionBuildings) viewer.scene.primitives.remove(ionBuildings);
  ionBuildings = tileset;
  if (localBuildings) localBuildings.show = false;
  tileset.tileFailed.addEventListener(error => {
    if (ionBuildings !== tileset || !tileset.show) return;
    console.warn('NYC 3D tile failed:', error.message);
    loadLocalBuildings().then(() => { $('#status').textContent = 'NYC tiles stopped loading · Using bundled building shapes'; });
  });
  $('#status').textContent = 'NYC 3D Buildings · Cesium ion · 2014 survey';
}
async function initMap() {
  if (!window.Cesium) throw Error('CesiumJS could not load. Check your internet connection and reload. The listing browser is still available.');
  viewer = new Cesium.Viewer('cesium-map', {baseLayer:new Cesium.ImageryLayer(new Cesium.OpenStreetMapImageryProvider({url:'https://tile.openstreetmap.org/'})),baseLayerPicker:false,geocoder:false,animation:false,timeline:false,homeButton:false,navigationHelpButton:false,sceneModePicker:false,infoBox:false,selectionIndicator:false,fullscreenButton:false});
  viewer.scene.globe.depthTestAgainstTerrain = false;
  viewer.scene.backgroundColor = Cesium.Color.fromCssColorString('#cddde2');
  viewer.scene.globe.enableLighting = false;
  streetLayer = viewer.imageryLayers.get(0);
  try { await setBasemap('aerial'); }
  catch (error) { console.warn('Aerial imagery unavailable:',error); $('#status').textContent = 'Aerial imagery unavailable · Showing street map'; }
  for (const location of data.locations) {
    if (!location.longitude) continue;
    const count = data.listings.filter(listing => listing.locationKey === location.key).length;
    const color = Cesium.Color.fromCssColorString(colors[location.precision] || '#555');
    const entity = viewer.entities.add({id:location.key,position:Cesium.Cartesian3.fromDegrees(location.longitude,location.latitude,55),point:{pixelSize:14,color,outlineColor:Cesium.Color.WHITE,outlineWidth:3,disableDepthTestDistance:Number.POSITIVE_INFINITY},label:{text:String(count),font:'bold 13px sans-serif',fillColor:Cesium.Color.WHITE,showBackground:true,backgroundColor:color,pixelOffset:new Cesium.Cartesian2(0,-27),disableDepthTestDistance:Number.POSITIVE_INFINITY,distanceDisplayCondition:new Cesium.DistanceDisplayCondition(0,22000)}});
    markers.set(location.key, entity);
    if (location.precision === 'Approximate area') entity.ellipse = new Cesium.EllipseGraphics({semiMinorAxis:180,semiMajorAxis:180,material:color.withAlpha(.13),height:1});
  }
  viewer.screenSpaceEventHandler.setInputAction(click => { const hit = viewer.scene.pick(click.position); if (hit?.id && markers.has(hit.id.id)) select(hit.id.id); }, Cesium.ScreenSpaceEventType.LEFT_CLICK);
  home(); render();
  await loadLocalBuildings();
  const savedToken = sessionStorage.getItem('apartmentAtlasIonToken');
  if (savedToken) {
    try { await loadIonBuildings(savedToken); }
    catch (error) {
      console.warn('NYC 3D Buildings unavailable:', error);
      $('#status').textContent = 'Bundled building shapes · Connect Cesium ion for NYC 3D Buildings';
    }
  } else {
    $('#status').textContent = 'Bundled building shapes · Connect Cesium ion for NYC 3D Buildings';
  }
  window.mapReady = true;
}
async function init() {
  const response = await fetch('data/listings.json?rev=20261111-3', {cache:'no-store'});
  if (!response.ok) throw Error(`Listing data could not load (${response.status}).`);
  data = await response.json();
  try {
    const contactResponse = await fetch('data/contacts.json?rev=20261111-2', {cache:'no-store'});
    if (!contactResponse.ok) throw Error(`Contact data could not load (${contactResponse.status}).`);
    contacts = await contactResponse.json();
  } catch (error) {
    console.warn(error);
    $('#contact-summary').textContent = 'Contact data could not load. Refresh the page or use the contacts CSV.';
  }
  loadOutreach();
  $('#contact-search').addEventListener('input', renderContacts);
  $('#outreach-export').addEventListener('click', exportOutreach);
  $('#outreach-close').addEventListener('click', () => { saveComposer(false); $('#outreach-composer').hidden = true; activeContactId = null; renderContacts(); });
  $('#outreach-template').addEventListener('change', () => {
    const record = contacts.find(item => item['Listing ID'] === activeContactId);
    if (!record) return;
    const generated = messageTemplate(record, $('#outreach-template').value);
    $('#outreach-subject').value = generated.subject;
    $('#outreach-body').value = generated.body;
    saveComposer();
  });
  for (const id of ['outreach-email','outreach-subject','outreach-body']) $('#'+id).addEventListener('input', () => saveComposer(false));
  $('#outreach-save').addEventListener('click', () => saveComposer());
  $('#outreach-copy').addEventListener('click', copyComposer);
  $('#outreach-email-open').addEventListener('click', openEmailDraft);
  $('#outreach-sent').addEventListener('click', markOutreachSent);
  renderContacts();
  $('#mapped-count').textContent = `${data.locations.length} mapped locations`;
  for (const hood of [...new Set(data.listings.map(listing => listing.Neighborhood))].sort()) $('#hood').add(new Option(hood,hood));
  for (const source of [...new Set(data.listings.map(sourceName))].sort()) $('#source').add(new Option(source,source));
  for (const id of ['search','hood','min-price','price','related','occupied','sort','source','type','dishwasher','deposit','credit','lease','utilities','laundry']) $('#'+id).addEventListener(id === 'search' ? 'input' : 'change',render);
  $('#clear').addEventListener('click', () => { for (const id of ['search','hood','source','type','dishwasher','deposit','credit','lease','utilities','laundry']) $('#'+id).value=''; $('#min-price').value='0'; $('#price').value='99999'; $('#related').checked=true; $('#occupied').checked=true; $('#sort').value='location'; render(); });
  $('#home').addEventListener('click',home);
  $('#view').addEventListener('click',setView);
  $('#basemap').addEventListener('click', async () => {
    try { await setBasemap(basemapMode === 'aerial' ? 'street' : 'aerial'); }
    catch (error) { console.warn('Aerial imagery unavailable:',error); $('#status').textContent = 'Aerial imagery unavailable · Showing street map'; }
  });
  $('#building-source').addEventListener('click', () => showBuildingPanel($('#building-panel').hidden));
  $('#use-local').addEventListener('click', async () => { if (viewer) await loadLocalBuildings(); showBuildingPanel(false); });
  $('#hide-buildings').addEventListener('click', () => {
    if (localBuildings) localBuildings.show = false;
    if (ionBuildings) ionBuildings.show = false;
    $('#status').textContent = `Building models hidden · ${basemapMode === 'aerial' ? 'Aerial imagery' : 'Street map'} remains visible`;
    showBuildingPanel(false);
  });
  $('#ion-form').addEventListener('submit', async event => {
    event.preventDefault();
    if (!viewer) return;
    const token = $('#ion-token').value.trim() || sessionStorage.getItem('apartmentAtlasIonToken') || '';
    if (!token) { $('#building-message').textContent = 'Paste a read-only Cesium ion token to load this building layer.'; return; }
    $('#building-message').textContent = 'Connecting to Cesium ion…';
    try {
      await loadIonBuildings(token);
      if (token) sessionStorage.setItem('apartmentAtlasIonToken',token);
      $('#ion-token').value = '';
      $('#building-message').textContent = 'Connected to New York City 3D Buildings.';
      showBuildingPanel(false);
    } catch (error) {
      console.warn('Cesium ion connection failed:', error);
      $('#building-message').textContent = 'Could not load the asset. Check that this token has assets:read access to asset 75343.';
      $('#status').textContent = 'Bundled building shapes · NYC 3D Buildings unavailable';
    }
  });
  render();
  if ($('.workspace').dataset.view !== 'contacts') await initMap();
}
initNavigation();
init().catch(error => { $('#status').textContent = error.message; console.error(error); });
