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
    # ---- Day 2: harder tasks. Each hides a JavaScript behaviour that differs from Python. ----
    dict(id="pad_start", entry_point="padNumber", source="""function padNumber(n, width) {
  return String(n).padStart(width, "0");
}""", visible=["assert padNumber(7, 3) == '007'"],
        hidden=["assert padNumber(-5, 4) == '00-5'", "assert padNumber(1234, 2) == '1234'"]),
    dict(id="parse_int_prefix", entry_point="toNumber", source="""function toNumber(s) {
  const n = parseInt(s, 10);
  return Number.isNaN(n) ? 0 : n;
}""", visible=["assert toNumber('42') == 42"],
        hidden=["assert toNumber('42px') == 42", "assert toNumber('px') == 0", "assert toNumber('  -7.9') == -7"]),
    dict(id="round_half", entry_point="roundHalf", source="""function roundHalf(x) {
  return Math.round(x);
}""", visible=["assert roundHalf(1.4) == 1"],
        hidden=["assert roundHalf(2.5) == 3", "assert roundHalf(-2.5) == -2", "assert roundHalf(0.5) == 1"]),
    dict(id="default_sort", entry_point="sortDefault", source="""function sortDefault(nums) {
  return [...nums].sort();
}""", visible=["assert sortDefault([3, 1, 2]) == [1, 2, 3]"],
        hidden=["assert sortDefault([10, 9, 1]) == [1, 10, 9]", "assert sortDefault([100, 25, 3]) == [100, 25, 3]"]),
    dict(id="substring_clamp", entry_point="lastN", source="""function lastN(s, n) {
  return s.substring(s.length - n);
}""", visible=["assert lastN('hello', 2) == 'lo'"],
        hidden=["assert lastN('hi', 5) == 'hi'", "assert lastN('abc', 0) == ''"]),
    dict(id="js_truthiness", entry_point="firstTruthy", source="""function firstTruthy(arr) {
  return arr.find(x => x) ?? null;
}""", visible=["assert firstTruthy([0, '', 3]) == 3"],
        hidden=["assert firstTruthy([0, [], 5]) == []", "assert firstTruthy([0, '', None]) is None", "assert firstTruthy([False, {}, 1]) == {}"]),
    dict(id="int32", entry_point="toInt32", source="""function toInt32(x) {
  return x | 0;
}""", visible=["assert toInt32(3.9) == 3"],
        hidden=["assert toInt32(-3.9) == -3", "assert toInt32(2 ** 31) == -2147483648", "assert toInt32(2 ** 32 + 5) == 5"]),
    dict(id="caesar", entry_point="caesarShift", source="""function caesarShift(s, k) {
  return s.replace(/[a-z]/g, c =>
    String.fromCharCode(((c.charCodeAt(0) - 97 + k) % 26 + 26) % 26 + 97));
}""", visible=["assert caesarShift('abc', 1) == 'bcd'"],
        hidden=["assert caesarShift('a-z!', -1) == 'z-y!'", "assert caesarShift('Hi', 27) == 'Hj'"]),
    dict(id="days_between", entry_point="daysBetween", source="""function daysBetween(a, b) {
  return Math.round((new Date(b) - new Date(a)) / 86400000);
}""", visible=["assert daysBetween('2026-01-01', '2026-01-11') == 10"],
        hidden=["assert daysBetween('2024-02-28', '2024-03-01') == 2", "assert daysBetween('2026-03-05', '2026-03-01') == -4"]),
    dict(id="word_freq", entry_point="wordFreq", source="""function wordFreq(s) {
  const out = {};
  for (const w of s.toLowerCase().split(/[^a-z']+/)) {
    if (w) out[w] = (out[w] || 0) + 1;
  }
  return out;
}""", visible=["assert wordFreq('a b a') == {'a': 2, 'b': 1}"],
        hidden=["assert wordFreq('') == {}", "assert wordFreq(\"Don't stop, DON'T!\") == {\"don't\": 2, 'stop': 1}"]),
    dict(id="flatten_deep", entry_point="flattenDeep", source="""function flattenDeep(arr) {
  return arr.flat(Infinity);
}""", visible=["assert flattenDeep([1, [2, 3]]) == [1, 2, 3]"],
        hidden=["assert flattenDeep([[[1]], [2, [3, [4]]]]) == [1, 2, 3, 4]", "assert flattenDeep([]) == []"]),
    dict(id="unique_by", entry_point="uniqueBy", source="""function uniqueBy(items, key) {
  const seen = new Set();
  return items.filter(it => !seen.has(it[key]) && seen.add(it[key]));
}""", visible=["assert uniqueBy([{'id': 1}, {'id': 1}], 'id') == [{'id': 1}]"],
        hidden=["assert uniqueBy([{'id': 2, 'v': 'a'}, {'id': 1}, {'id': 2, 'v': 'b'}], 'id') == [{'id': 2, 'v': 'a'}, {'id': 1}]"]),
    dict(id="capitalize_first", entry_point="capitalizeFirst", source="""function capitalizeFirst(s) {
  return s.charAt(0).toUpperCase() + s.slice(1);
}""", visible=["assert capitalizeFirst('hello') == 'Hello'"],
        hidden=["assert capitalizeFirst('hELLO') == 'HELLO'", "assert capitalizeFirst('') == ''"]),
    dict(id="split_limit", entry_point="firstTwo", source="""function firstTwo(s) {
  return s.split(",", 2);
}""", visible=["assert firstTwo('a,b') == ['a', 'b']"],
        hidden=["assert firstTwo('a,b,c,d') == ['a', 'b']", "assert firstTwo('x') == ['x']"]),
    dict(id="replace_first", entry_point="replaceFirst", source="""function replaceFirst(s, a, b) {
  return s.replace(a, b);
}""", visible=["assert replaceFirst('cat', 'c', 'b') == 'bat'"],
        hidden=["assert replaceFirst('aaa', 'a', 'b') == 'baa'", "assert replaceFirst('abc', 'x', 'y') == 'abc'"]),
]

if __name__ == "__main__":
    out = Path(__file__).with_name("js_to_python.jsonl")
    with out.open("w") as f:
        for t in TASKS:
            f.write(json.dumps({"id": t["id"], "source_lang": "javascript", "entry_point": t["entry_point"],
                                "source": t["source"], "visible_tests": t["visible"],
                                "hidden_tests": t["hidden"]}) + "\n")
    print(f"wrote {len(TASKS)} tasks to {out}")
