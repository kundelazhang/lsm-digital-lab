const http = require("node:http");
const fs = require("node:fs");
const path = require("node:path");
const root = __dirname;
const types = {".html":"text/html; charset=utf-8",".css":"text/css; charset=utf-8",".js":"text/javascript; charset=utf-8",".json":"application/json; charset=utf-8",".svg":"image/svg+xml"};
const server = http.createServer((req,res) => {
  const pathname = decodeURIComponent(new URL(req.url, "http://localhost").pathname);
  let file = path.join(root, pathname === "/" ? "index.html" : pathname);
  if (!file.startsWith(root)) { res.writeHead(403); return res.end("Forbidden"); }
  fs.stat(file, (err,stat) => {
    if (err || !stat.isFile()) file = path.join(root,"index.html");
    fs.readFile(file,(readErr,data) => {
      if (readErr) { res.writeHead(500); return res.end("Server error"); }
      res.writeHead(200,{"Content-Type":types[path.extname(file)] || "application/octet-stream","Cache-Control":"public, max-age=300"});
      res.end(data);
    });
  });
});
const port = Number(process.env.PORT || 3000);
server.listen(port,"0.0.0.0",()=>console.log("LSM Digital Lab listening on "+port));
