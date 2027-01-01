#!/usr/bin/env node
/* Runs the COMPASS Monkey C sources without the SDK, by turning them into JavaScript.
 *
 *   echo '{"views": [...], "parse": [...], "find": [...]}' | node scripts/mc_run.js faces/compass
 *
 * Previews and tests go through the real .mc files, so they can't drift from the face. It knows only the
 * part of the language and API this face uses, and says nothing about memory, types or fonts on a watch:
 * the simulator still has the last word. Integer division differs (JS has none), so the face avoids it.
 */
const fs = require("fs");
const path = require("path");
const vm = require("vm");

const face = process.argv[2];
const input = JSON.parse(fs.readFileSync(0, "utf8"));
const read = (f) => fs.readFileSync(path.join(face, "source", f), "utf8");

function toJs(src) {
  return src
    .replace(/^import .*$/gm, "")
    .replace(/\bprivate (var|function)\b/g, "$1")
    .replace(/\((\w+) has :(\w+)\)/g, '("$2" in $1)')
    .replace(/(\w+) instanceof Number/g, "Number.isInteger($1)")
    .replace(/(\w+) instanceof String/g, '(typeof $1 === "string")')
    .replace(/\.length\(\)/g, ".length")
    .replace(/^\s*WatchFace\.initialize\(\);$/gm, "");
}

// module X { ... } / class X extends Y { ... } -> an object with the functions and constants
function wrap(src) {
  const js = toJs(src);
  const head = js.match(/^(?:module (\w+)|class (\w+) extends [\w.]+) \{$/m);
  const body = js.slice(head.index + head[0].length, js.lastIndexOf("}"));
  const names = [...body.matchAll(/^ {4}(?:function|const) (\w+)/gm)].map((m) => m[1]);
  return `(function () {${body}\nreturn {${names.join(", ")}};})()`;
}

const define = (proto, name, value) => Object.defineProperty(proto, name, { value });

function world(view) {
  const calls = [];
  const fonts = input.fonts || {};
  const record = (name) => (...args) => { calls.push([name, ...args]); };
  const dc = {
    getWidth: () => 240,
    getHeight: () => 240,
    getTextWidthInPixels: (s, font) => [...s].reduce((w, ch) => w + (fonts[font][ch] || 0), 0),
  };
  for (const f of ["setColor", "clear", "setAntiAlias", "setPenWidth", "drawLine", "drawCircle", "fillCircle",
    "drawArc", "drawText", "fillPolygon", "fillRectangle", "setClip", "clearClip"]) {
    dc[f] = record(f);
  }
  const names = new Proxy({}, { get: (_, k) => String(k) });
  const sandbox = {
    Math: { sin: Math.sin, cos: Math.cos, PI: Math.PI },
    Graphics: names,
    Rez: { Fonts: new Proxy({}, { get: (_, k) => "font:" + String(k) }), Strings: names },
    WatchUi: { requestUpdate: () => {}, loadResource: (id) => (id.startsWith("font:") ? id.slice(5) : input.strings[id]) },
    System: {
      getClockTime: () => ({ hour: view.hour, min: view.min, sec: view.sec || 0 }),
      getDeviceSettings: () => ({ is24Hour: view.is24 !== false }),
    },
    Time: { now: () => 0, FORMAT_SHORT: 0 },
    Gregorian: { info: () => ({ day_of_week: view.day }) },
    Application: {
      Properties: {
        getValue: (key) => {
          const all = { ...input.props, ...view.props };
          if (!(key in all)) { throw new Error("no property " + key); }
          return all[key];
        },
      },
    },
  };
  const context = vm.createContext(sandbox);
  vm.runInContext("this.S = String.prototype; this.N = Number.prototype; this.A = Array.prototype;", context);
  define(sandbox.S, "toCharArray", function () { return [...this]; });
  define(sandbox.S, "toNumber", function () { return this.codePointAt(0); }); // used on characters only
  define(sandbox.N, "format", function (f) { return String(this).padStart(Number(f.match(/%0(\d)d/)[1]), "0"); });
  define(sandbox.S, "find", function (s) { const i = this.indexOf(s); return i < 0 ? null : i; });
  define(sandbox.N, "toNumber", function () { return Math.trunc(this); });
  define(sandbox.N, "toChar", function () { return String.fromCodePoint(this); });
  define(sandbox.A, "size", function () { return this.length; });
  define(sandbox.A, "add", function (v) { this.push(v); });
  // arrays made on this side of the context
  if (!Array.prototype.size) {
    define(Array.prototype, "size", function () { return this.length; });
  }
  for (const name of ["Schedule", "HandText"]) {
    vm.runInContext(`var ${name} = ${wrap(read(name + ".mc"))};`, context);
  }
  return { context, sandbox, dc, calls };
}

const out = { views: [], parse: [], find: [], word: [] };
for (const view of input.views || []) {
  const w = world(view);
  vm.runInContext(`var View = ${wrap(read("CompassView.mc"))}; View.initialize();`, w.context);
  w.sandbox.View.onLayout(w.dc);
  if (view.asleep) { w.sandbox.View.onEnterSleep(); }
  if (view.slow) { w.sandbox.View.stopSeconds(); }
  w.sandbox.View.onUpdate(w.dc);
  if (view.partial !== undefined) { // one more second, drawn over the minute's picture
    view.sec = view.partial;
    w.calls.push(["partial"]);
    w.sandbox.View.onPartialUpdate(w.dc);
  }
  out.views.push(w.calls);
}
const plain = world({});
for (const text of input.parse || []) {
  out.parse.push(plain.sandbox.Schedule.parseHours(text));
}
for (const [windows, day, now] of input.find || []) {
  out.find.push(plain.sandbox.Schedule.find(windows, day, now));
}
for (const [text, scale, room] of input.word || []) {
  out.word.push(plain.sandbox.HandText.word(text, scale, room));
}
process.stdout.write(JSON.stringify(out));
