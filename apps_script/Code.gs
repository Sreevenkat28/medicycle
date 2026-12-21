/**
 * MediCycle - verification code sender (Google Apps Script)
 *
 * Emails 6-digit codes from the Gmail account that owns this script. The MediCycle app calls it.
 *
 * SETUP (once):
 *  1. Project Settings (gear) -> Script properties -> add  SECRET = a long random string (30+ characters).
 *  2. Pick the function  authorize  at the top, press Run, and approve the permission.
 *  3. Deploy -> New deployment -> Web app. Execute as: Me. Who has access: Anyone. Copy the /exec URL.
 *  4. Streamlit -> Settings -> Secrets:
 *       MEDICYCLE_MAIL_URL = "<the /exec URL>"
 *       MEDICYCLE_MAIL_TOKEN = "<the same value as SECRET>"
 *
 * Requests without the right SECRET are refused, and only the fixed code email can be sent.
 * Never paste the real SECRET into this file: the repo is public.
 */
var MAX_PER_HOUR = 10;
var EMAIL_RE = /^[^@\s,;<>]+@[^@\s,;<>]+\.[^@\s,;<>]{2,}$/;

function doPost(e) {
  try {
    var data = JSON.parse(e.postData.contents);
    var secret = PropertiesService.getScriptProperties().getProperty('SECRET');
    if (!secret || data.token !== secret) return reply_({ ok: false, error: 'unauthorized' });

    var to = String(data.to || '').trim().toLowerCase();
    if (to.length > 254 || !EMAIL_RE.test(to)) return reply_({ ok: false, error: 'bad_email' });
    var code = String(data.code || '');
    if (!/^\d{6}$/.test(code)) return reply_({ ok: false, error: 'bad_code' });
    if (MailApp.getRemainingDailyQuota() < 1) return reply_({ ok: false, error: 'daily_limit' });

    var cache = CacheService.getScriptCache();
    var key = 'rl_' + Utilities.base64EncodeWebSafe(
        Utilities.computeDigest(Utilities.DigestAlgorithm.SHA_256, to));
    var sent = Number(cache.get(key) || 0);
    if (sent >= MAX_PER_HOUR) return reply_({ ok: false, error: 'rate_limited' });
    cache.put(key, String(sent + 1), 3600);

    MailApp.sendEmail({
      to: to,
      name: 'MediCycle',
      subject: 'Your MediCycle code',
      body: 'Your MediCycle verification code is ' + code + '\n\n' +
            'It works once and expires in 10 minutes. Never share it.\n' +
            'If you did not request this, you can ignore this email.'
    });
    return reply_({ ok: true });
  } catch (err) {
    return reply_({ ok: false, error: 'server_error' });
  }
}

// Open the /exec URL in a browser to check that the script is deployed.
function doGet() {
  return reply_({ ok: true, service: 'medicycle-mailer' });
}

// Run once from the editor so Google asks for permission to send mail.
function authorize() {
  Logger.log('Emails left today: ' + MailApp.getRemainingDailyQuota());
}

function reply_(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
}
