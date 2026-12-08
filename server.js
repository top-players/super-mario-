const http = require("http");
const fs = require("fs");
const path = require("path");

const PORT = 8000;

const ROUTES = {
  "/": path.join(__dirname, "index.html"),
  "/2d": path.join(__dirname, "index.html"),
  "/3d": path.join(__dirname, "3d.html"),
};

const server = http.createServer((req, res) => {
  const filePath = ROUTES[req.url];
  if (!filePath) {
    res.writeHead(404, { "Content-Type": "text/plain" });
    res.end("Not Found");
    return;
  }

  fs.readFile(filePath, (err, data) => {
    if (err) {
      res.writeHead(500, { "Content-Type": "text/plain" });
      res.end("Error loading page");
      return;
    }
    res.writeHead(200, { "Content-Type": "text/html; charset=utf-8" });
    res.end(data);
  });
});

server.listen(PORT, "127.0.0.1", () => {
  console.log(`Mario Run 2D (Improved) live at http://localhost:${PORT}`);
  console.log(`Mario Run 3D live at http://localhost:${PORT}/3d`);
});
