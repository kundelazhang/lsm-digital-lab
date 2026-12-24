const http = require("node:http");
const fs = require("node:fs");
const path = require("node:path");
const root = __dirname;
const types = {".html":"text/html; charset=utf-8",".css":"text/css; charset=utf-8",".js":"text/javascript; charset=utf-8",".json":"application/json; charset=utf-8",".svg":"image/svg+xml"};
const routes = new Map([["/","index.html"],["/console","console.html"],["/console/","console.html"],["/agents","agents.html"],["/agents/","agents.html"]]);

async function githubJson(endpoint) {
  const response = await fetch("https://api.github.com/repos/kundelazhang/k-ticket/" + endpoint, {
    headers: { "Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "LSM-Control-Tower" },
    signal: AbortSignal.timeout(9000)
  });
  if (!response.ok) throw new Error("GitHub API returned " + response.status);
  return response.json();
}
function agentReports(comments) {
  const roles = [
    ["AGENT-01","CTO","总体协调与技术决策"],
    ["AGENT-02","FRONTEND","前端工程交付"],
    ["AGENT-03","BACKEND","后端与 API"],
    ["AGENT-04","AI","AI 能力与集成"],
    ["AGENT-05","QA / SECURITY","质量与安全测试"],
    ["AGENT-06","INTEGRATOR","前后端集成"],
    ["AGENT-07","INDEPENDENT AUDITOR","独立安全审计"]
  ];
  return roles.map(([id,role,scope]) => {
    const matches = comments.filter(c => new RegExp(id, "i").test(c.body || "")).sort((a,b) => Date.parse(a.created_at || 0) - Date.parse(b.created_at || 0));
    const latest = matches[matches.length - 1];
    if (!latest) return {id,role,scope,status:"No report",reportedAt:null,reporter:null,acknowledged:false,url:null,summary:"尚无可识别的角色汇报"};
    const body = latest.body || "";
    const statusMatch = body.match(/(?:\*\*)?Status\s*[:：]\s*([^\n*]+)/i);
    const status = statusMatch ? statusMatch[1].trim().replace(/\*+$/,"") : (/ACK V1\.1/i.test(body) ? "Acknowledged" : "Reported");
    return {
      id,role,scope,status,reportedAt:latest.created_at,
      reporter:latest.user?.login || null,
      acknowledged:/ACK V1\.1/i.test(body),
      url:latest.html_url || latest.url || null,
      summary:body.replace(/<[^>]*>/g," ").replace(/\s+/g," ").slice(0,280)
    };
  });
}
async function controlTowerData() {
  const [issues, pulls, comments] = await Promise.all([
    githubJson("issues?state=all&per_page=30&sort=updated&direction=desc"),
    githubJson("pulls?state=all&per_page=20&sort=updated&direction=desc"),
    githubJson("issues/35/comments?per_page=100")
  ]);
  return {
    source: "GitHub REST API · kundelazhang/k-ticket",
    fetchedAt: new Date().toISOString(),
    agents: agentReports(comments),
    agentSource: "K-Ticket Issue #35 comments · agent-reported, not runtime heartbeat",
    issues: issues.filter(x => !x.pull_request).map(x => ({
      number: x.number, title: x.title, state: x.state, updatedAt: x.updated_at,
      url: x.html_url, comments: x.comments, labels: (x.labels || []).map(l => l.name),
      assignees: (x.assignees || []).map(a => a.login), milestone: x.milestone?.title || null
    })),
    pulls: pulls.map(x => ({
      number: x.number, title: x.title, state: x.state, draft: x.draft,
      updatedAt: x.updated_at, url: x.html_url, head: x.head.ref, base: x.base.ref,
      mergedAt: x.merged_at
    }))
  };
}

const server = http.createServer(async (req,res) => {
  let pathname;
  try { pathname = decodeURIComponent(new URL(req.url, "http://localhost").pathname); }
  catch { res.writeHead(400); return res.end("Bad request"); }
  if (pathname === "/api/control-tower") {
    try {
      const data = await controlTowerData();
      res.writeHead(200, {"Content-Type":"application/json; charset=utf-8","Cache-Control":"no-store","X-Data-Source":"GitHub REST API"});
      return res.end(JSON.stringify(data));
    } catch (error) {
      res.writeHead(502, {"Content-Type":"application/json; charset=utf-8","Cache-Control":"no-store"});
      return res.end(JSON.stringify({error:"Unable to load GitHub project data",detail:error.message,source:"GitHub REST API",fetchedAt:new Date().toISOString()}));
    }
  }
  const relative = routes.get(pathname) || pathname.replace(/^\\/+/, "");
  const file = path.resolve(root, relative);
  if (!file.startsWith(root + path.sep) && file !== path.join(root,"index.html")) { res.writeHead(403); return res.end("Forbidden"); }
  fs.stat(file, (err,stat) => {
    if (err || !stat.isFile()) { res.writeHead(404,{"Content-Type":"text/plain; charset=utf-8"}); return res.end("Not found"); }
    fs.readFile(file,(readErr,data) => {
      if (readErr) { res.writeHead(500); return res.end("Server error"); }
      res.writeHead(200,{"Content-Type":types[path.extname(file)] || "application/octet-stream","Cache-Control":"no-store"});
      res.end(data);
    });
  });
});
const port = Number(process.env.PORT || 3000);
server.listen(port,"0.0.0.0",()=>console.log("LSM Digital Lab listening on "+port));