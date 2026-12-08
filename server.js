import http from "http";
import fs from "fs";
import path from "path";
import { fileURLToPath } from "url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const PORT = 8000;

const ROUTES = {
  "/": path.join(__dirname, "index.html"),
  "/2d": path.join(__dirname, "index.html"),
  "/3d": path.join(__dirname, "3d.html"),
  "/mario-fireball.mp3": path.join(__dirname, "mario-fireball.mp3"),
  "/deagle-shot-sounds-from-csgo.mp3": path.join(__dirname, "deagle-shot-sounds-from-csgo.mp3"),
  "/the_mountain-retro-game-593063.mp3": path.join(__dirname, "the_mountain-retro-game-593063.mp3"),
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
    const type = filePath.endsWith(".mp3") ? "audio/mpeg" : "text/html; charset=utf-8";
    res.writeHead(200, { "Content-Type": type });
    res.end(data);
  });
});

server.listen(PORT, "127.0.0.1", () => {
  console.log(`Mario Run 2D (Improved) live at http://localhost:${PORT}`);
  console.log(`Mario Run 3D live at http://localhost:${PORT}/3d`);
});
