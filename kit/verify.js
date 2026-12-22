// Check one account proof with Node's built-in crypto only. Exit 0 = valid.
const crypto = require("crypto"), fs = require("fs");
const pr = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
const b64u = s => Buffer.from(s.replace(/-/g, "+").replace(/_/g, "/"), "base64");
const signed = Buffer.from(pr.signed_b64, "base64");
const key = crypto.createPublicKey({key: Buffer.concat([Buffer.from("302a300506032b6570032100", "hex"), b64u(pr.pub)]), format: "der", type: "spki"});
if (!crypto.verify(null, signed, key, b64u(pr.sig))) { console.log("INVALID: signature"); process.exit(1); }
const body = JSON.parse(signed.toString("utf8")).content, H = s => crypto.createHash("sha256").update(s, "utf8").digest("hex");
let h = H(JSON.stringify(pr.account));
for (const [sib, right] of pr.path) h = H(right ? sib + h : h + sib);
if (h !== body.accounts_root) { console.log("INVALID: account not in the settlement"); process.exit(1); }
console.log(`VALID: ${pr.account[0]} holds ${pr.account[1]} at height ${body.height}`);
