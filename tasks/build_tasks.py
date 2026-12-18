"""Writes tasks/js_to_python.jsonl. Edit the TASKS list here, then run: python tasks/build_tasks.py"""
import json
from pathlib import Path

TASKS = [
    dict(id="clamp", entry_point="clamp", source="""function clamp(x, lo, hi) {
  return Math.min(Math.max(x, lo), hi);
}""", visible=["assert clamp(5, 0, 3) == 3", "assert clamp(-1, 0, 3) == 0"],
        hidden=["assert clamp(2, 0, 3) == 2", "assert clamp(0, 0, 0) == 0", "assert clamp(-5, -10, -6) == -6"]),
    dict(id="reverse_words", entry_point="reverseWords", source="""function reverseWords(s) {
  return s.trim().split(/\\s+/).reverse().join(" ");
}""", visible=["assert reverseWords('hello world') == 'world hello'"],
        hidden=["assert reverseWords('  a  b   c ') == 'c b a'", "assert reverseWords('one') == 'one'"]),
    dict(id="count_vowels", entry_point="countVowels", source="""function countVowels(s) {
  let n = 0;
  for (const ch of s.toLowerCase()) if ("aeiou".includes(ch)) n++;
  return n;
}""", visible=["assert countVowels('Data') == 2"],
        hidden=["assert countVowels('') == 0", "assert countVowels('AEIOUxyz') == 5", "assert countVowels('rhythm') == 0"]),
    dict(id="int_division", entry_point="avgFloor", source="""function avgFloor(nums) {
  if (nums.length === 0) return 0;
  return Math.floor(nums.reduce((a, b) => a + b, 0) / nums.length);
}""", visible=["assert avgFloor([1, 2, 4]) == 2"],
        hidden=["assert avgFloor([]) == 0", "assert avgFloor([-1, -2]) == -2", "assert avgFloor([5]) == 5"]),
    dict(id="trunc_negative", entry_point="toInt", source="""function toInt(x) {
  return Math.trunc(x);
}""", visible=["assert toInt(3.7) == 3"],
        hidden=["assert toInt(-3.7) == -3", "assert toInt(-0.2) == 0", "assert toInt(8.0) == 8"]),
    dict(id="js_modulo", entry_point="jsMod", source="""function jsMod(a, b) {
  return a % b;   // JS keeps the sign of a
}""", visible=["assert jsMod(7, 3) == 1"],
        hidden=["assert jsMod(-7, 3) == -1", "assert jsMod(7, -3) == 1", "assert jsMod(-6, 3) == 0"]),
    dict(id="dedupe_keep_order", entry_point="dedupe", source="""function dedupe(arr) {
  return [...new Set(arr)];
}""", visible=["assert dedupe([3, 1, 3, 2, 1]) == [3, 1, 2]"],
        hidden=["assert dedupe([]) == []", "assert dedupe(['b', 'a', 'b']) == ['b', 'a']"]),
    dict(id="group_by_length", entry_point="groupByLength", source="""function groupByLength(words) {
  const out = {};
  for (const w of words) {
    (out[w.length] ??= []).push(w);
  }
  return out;
}""", visible=["assert groupByLength(['a', 'bb', 'c']) == {1: ['a', 'c'], 2: ['bb']}"],
        hidden=["assert groupByLength([]) == {}", "assert groupByLength(['xyz', 'ab', 'cde']) == {3: ['xyz', 'cde'], 2: ['ab']}"]),
    dict(id="sort_numbers", entry_point="sortDesc", source="""function sortDesc(nums) {
  return [...nums].sort((a, b) => b - a);
}""", visible=["assert sortDesc([1, 3, 2]) == [3, 2, 1]"],
        hidden=["assert sortDesc([10, 9, 100]) == [100, 10, 9]", "assert sortDesc([]) == []"]),
    dict(id="running_max", entry_point="runningMax", source="""function runningMax(nums) {
  const out = [];
  let best = -Infinity;
  for (const x of nums) { best = Math.max(best, x); out.push(best); }
  return out;
}""", visible=["assert runningMax([1, 3, 2]) == [1, 3, 3]"],
        hidden=["assert runningMax([]) == []", "assert runningMax([-5, -7, -1]) == [-5, -5, -1]"]),
    dict(id="parse_query", entry_point="parseQuery", source="""function parseQuery(q) {
  const out = {};
  for (const part of q.replace(/^\\?/, "").split("&")) {
    if (!part) continue;
    const [k, v = ""] = part.split("=");
    out[k] = v;
  }
  return out;
}""", visible=["assert parseQuery('?a=1&b=2') == {'a': '1', 'b': '2'}"],
        hidden=["assert parseQuery('') == {}", "assert parseQuery('x&y=') == {'x': '', 'y': ''}", "assert parseQuery('a=1&a=2') == {'a': '2'}"]),
    dict(id="chunk", entry_point="chunk", source="""function chunk(arr, size) {
  const out = [];
  for (let i = 0; i < arr.length; i += size) out.push(arr.slice(i, i + size));
  return out;
}""", visible=["assert chunk([1, 2, 3, 4, 5], 2) == [[1, 2], [3, 4], [5]]"],
        hidden=["assert chunk([], 3) == []", "assert chunk([1, 2], 5) == [[1, 2]]"]),
]

if __name__ == "__main__":
    out = Path(__file__).with_name("js_to_python.jsonl")
    with out.open("w") as f:
        for t in TASKS:
            f.write(json.dumps({"id": t["id"], "source_lang": "javascript", "entry_point": t["entry_point"],
                                "source": t["source"], "visible_tests": t["visible"],
                                "hidden_tests": t["hidden"]}) + "\n")
    print(f"wrote {len(TASKS)} tasks to {out}")
