// Shared settings for the form functions (files starting with "_" are not deployed as endpoints).

const SITE = "https://f1wealth.com";

// The only forms the copy relays to the live site: Gravity Forms form id -> page it lives on.
const FORMS = {
  1: "/event-speaker-financial-1-wealth-retire-with-confidence/",
  2: "/events-financial-1-wealth-retire-with-confidence/",
  4: "/smart-money-radio-financial-1-wealth-retire-with-confidence/",
};

const UA = "Mozilla/5.0 (compatible; f1wealth-copy-forms/1.0; +https://f1wealth.vercel.app)";

function readBody(req) {
  return new Promise((resolve, reject) => {
    const chunks = [];
    let size = 0;
    req.on("data", (c) => {
      size += c.length;
      if (size > 1024 * 1024) { reject(new Error("too large")); req.destroy(); return; }
      chunks.push(c);
    });
    req.on("end", () => resolve(Buffer.concat(chunks)));
    req.on("error", reject);
  });
}

function clientIp(req) {
  return (req.headers["x-forwarded-for"] || "").split(",")[0].trim() || req.socket?.remoteAddress || "";
}

module.exports = { SITE, FORMS, UA, readBody, clientIp };
