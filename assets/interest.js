/* Town interest pages: shared form handling.
   SIGNUP_URL: the Google Apps Script web app URL that writes each sign-up to the sign-up Sheet.
   META_PIXEL_ID: the Meta pixel ID. Leave '' to load no pixel. */
const SIGNUP_URL = 'https://script.google.com/a/macros/altitudebaseballcamps.com/s/AKfycbxnSJTiGv_1xY4emvA9hGrsagtw9334TqEVIa4acTkmQI8Qg7eAhRn48uzKoZPqEbu8/exec';
const META_PIXEL_ID = '';

(function () {
  if (META_PIXEL_ID) {
    !function(f,b,e,v,n,t,s){if(f.fbq)return;n=f.fbq=function(){n.callMethod?n.callMethod.apply(n,arguments):n.queue.push(arguments)};if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';n.queue=[];t=b.createElement(e);t.async=!0;t.src=v;s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}(window,document,'script','https://connect.facebook.net/en_US/fbevents.js');
    fbq('init', META_PIXEL_ID); fbq('track', 'PageView');
  }
  const f = document.getElementById('join'); if (!f) return;
  const q = new URLSearchParams(location.search);
  ['utm_source','utm_medium','utm_campaign','utm_content'].forEach(k => { if (f.elements[k]) f.elements[k].value = (q.get(k) || '').slice(0, 100); });
  const msg = document.getElementById('jmsg');
  f.addEventListener('submit', async e => {
    e.preventDefault();
    if (f.elements.website.value) return;            // spam trap
    const btn = f.querySelector('button'); btn.disabled = true; btn.textContent = 'Sending';
    const data = new URLSearchParams(new FormData(f)); data.delete('website'); data.set('page', location.pathname);
    if (!SIGNUP_URL) {                                 // not connected yet: hand the sign-up to the visitor's email app
      const body = [...data].map(([k, v]) => k + ': ' + v).join('\n');
      location.href = 'mailto:info@altitudebaseballcamps.com?subject=' + encodeURIComponent('Summer camp list: ' + f.elements.town.value) + '&body=' + encodeURIComponent(body);
      btn.disabled = false; btn.textContent = 'Notify me'; return;
    }
    try {
      await fetch(SIGNUP_URL, { method: 'POST', mode: 'no-cors', body: data });
      if (window.fbq) fbq('track', 'Lead', { content_name: f.elements.town.value });
      f.hidden = true; msg.hidden = false; msg.focus();
    } catch (err) {
      btn.disabled = false; btn.textContent = 'Notify me';
      document.getElementById('jerr').textContent = 'That did not go through. Check your connection and try again.';
    }
  });
})();
