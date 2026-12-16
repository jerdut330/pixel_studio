// Optional. Run "node dungeon-divers/pack.cjs" for a portable, offline copy.
const fs = require('node:fs');
const path = require('node:path');
const read = (file, encoding = 'utf8') => fs.readFileSync(path.join(__dirname, file), encoding);
const css = read('style.css').replace(/url\((\.\.\/fonts\/\w+\.ttf)\)/g,
  (_, file) => 'url(data:font/ttf;base64,' + read(file, 'base64') + ')');
const game = read('index.html')
  .replace('<link rel="stylesheet" href="style.css">', () => '<style>\n' + css + '</style>')
  .replace(/<script src="(\w+\.js)"><\/script>/g, (_, file) => '<script>\n' + read(file) + '</script>');
const out = path.resolve(__dirname, '../out');
fs.mkdirSync(out, {recursive: true});
fs.writeFileSync(path.join(out, 'Dungeon Divers.html'), game);

