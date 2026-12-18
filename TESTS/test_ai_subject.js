const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const path = require("node:path");

const app = fs.readFileSync(path.join(__dirname, "..", "app.js"), "utf8");

function extractFunction(name) {
  const start = app.indexOf(`function ${name}(`);
  assert.notEqual(start, -1, `Missing function ${name}`);
  const brace = app.indexOf("{", start);
  let depth = 0, quote = null, escaped = false;
  for (let i = brace; i < app.length; i++) {
    const c = app[i];
    if (quote) {
      if (escaped) escaped = false;
      else if (c === "\\") escaped = true;
      else if (c === quote) quote = null;
      continue;
    }
    if (c === "'" || c === '"' || c === "`") { quote = c; continue; }
    if (c === "{") depth++;
    if (c === "}" && --depth === 0) return app.slice(start, i + 1);
  }
  throw new Error(`Unclosed function ${name}`);
}

const sandbox = {
  clean: value => String(value ?? "").replace(/\s+/g, " ").trim(),
  normKey: value => String(value ?? "").normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "").replace(/đ/gi, "d").toLowerCase().trim(),
  normalizeTeacherName: value => String(value ?? "").replace(/\s/g, "").toLowerCase(),
  hdtntypeFromLabel: () => null,
  HDTN_TRACK_SUBJECTS: {},
  planSubjectCatalog: new Map(),
  selectedTeacher: "Đậm",
  TEACHER: "Đậm",
  displayTeachingSubject: () => "Giáo dục AI",
};
const names = [
  "teacherNamesFromCell",
  "extractSubject",
  "repairLegacyAISubjects",
  "curriculumSubjectKey",
  "normalizeSubjectForPlan",
  "isAISubject",
  "isValidOutputSubject",
  "displayScheduleSubject",
];
vm.createContext(sandbox);
vm.runInContext(names.map(extractFunction).join("\n"), sandbox);

const sourceCell = "GD ( AI) (Đậm)";
const teachers = sandbox.teacherNamesFromCell(sourceCell, ["Đậm"]);
assert.deepEqual(Array.from(teachers), ["Đậm"], "AI marker must not be parsed as a teacher");
const subject = sandbox.extractSubject(sourceCell, ["Đậm"]);
assert.equal(subject, "GD (AI)", "AI marker must be retained in the subject");
assert.equal(sandbox.normalizeSubjectForPlan(subject), "Giáo dục AI");
assert.equal(sandbox.curriculumSubjectKey(subject), "giaoducai");
assert.equal(sandbox.isAISubject(subject), true);
assert.equal(sandbox.isValidOutputSubject(subject), true);
assert.equal(sandbox.isValidOutputSubject("GD AI"), true);
assert.equal(sandbox.displayScheduleSubject({ monHoc: subject }), "GD (AI) (Đậm)");

const legacy = [{ monHoc: "GD", oNguon: "GD ( AI) (Đậm)" }];
sandbox.repairLegacyAISubjects(legacy);
assert.equal(legacy[0].monHoc, "GD (AI)", "saved legacy lessons should be repaired from source_cell");
assert.match(app, /counts\["Giáo dục AI"\]/, "Google Sheets summaries must include AI counts");
assert.match(app, /"giaoducai"/, "AI must remain a valid export subject");

console.log("PASS: GD (AI) is retained, recognized, counted, and displayed as a valid subject.");
