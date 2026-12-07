from pathlib import Path
import csv,json,sqlite3,collections
root=Path(__file__).resolve().parents[1];base=root/'app/src/main/assets';rows=list(csv.DictReader((base/'knowledge/tannin_aliases.csv').open()));idx={r['alias'].casefold():r for r in rows}
def normal(v):
 s=(v or '').strip(); limited=s.endswith('*');s=s.removesuffix('*').strip();r=idx.get(s.casefold());return (r['standard_level'] or 'Unknown') if r else 'Unknown',limited
# Keep exact source data alongside the standard value.
for f in ['grape_profile_kaggle_extracted.json','knowledge/grape_profile_internal.jsonl']:
 p=base/f;lines=p.suffix=='.jsonl';data=[json.loads(s) for s in p.read_text().splitlines() if s.strip()] if lines else json.loads(p.read_text())
 for r in data:
  r.setdefault('tannin_original',r.get('tannin'));r['tannin'],r['tannin_limited_evidence']=normal(r['tannin_original'])
 p.write_text(('\n'.join(json.dumps(r,ensure_ascii=False) for r in data)+'\n') if lines else json.dumps(data,ensure_ascii=False,indent=2)+'\n')
p=base/'wine_reviews.db';con=sqlite3.connect(p)
with con:
 cols={r[1] for r in con.execute('pragma table_info(wine_reviews)')}
 if 'tannin_original' not in cols:
  con.execute('alter table wine_reviews add column tannin_original TEXT');con.execute('update wine_reviews set tannin_original=tannin')
 for (v,) in con.execute('select distinct tannin_original from wine_reviews').fetchall():con.execute('update wine_reviews set tannin=? where tannin_original IS ?',(normal(v)[0],v))
assert con.execute('pragma integrity_check').fetchone()[0]=='ok';print('Review levels:',con.execute('select tannin,count(*) from wine_reviews group by tannin').fetchall());con.close()
# Generate runtime vocabulary from the single CSV source; generated code has no Android dependency.
entries='\n'.join('        '+json.dumps(r['alias'])+' to '+json.dumps(r['standard_level'])+',' for r in rows if r['standard_level'])
code=r'''package com.sheldondesousa.uncork.data.knowledge

// Generated from assets/knowledge/tannin_aliases.csv. Run scripts/standardize_tannin.py after editing it.
object TanninLevels {
    val levels = listOf("None", "Low", "Medium", "High", "Low to Medium", "Medium to High", "Low to High", "Unknown", "Not applicable")
    private val aliases = linkedMapOf(
ENTRIES
    )
    fun normalize(value: String?): String {
        val text = value.orEmpty().trim().removeSuffix("*").trim()
        return aliases.entries.firstOrNull { it.key.equals(text, ignoreCase = true) }?.value ?: "Unknown"
    }
    fun limitedEvidence(value: String?): Boolean = value.orEmpty().trim().endsWith("*")

    /** Conservative free-text matching: descriptors alone never establish a quantity. */
    fun fromText(value: String): String? {
        val text = value.lowercase().replace('-', ' ')
            .replace(Regex("\\b(low|medium|high)\\s+(body|bodied|acidity|acid)\\b"), " ")
        if (Regex("\\b(not|no|without|less)\\b").containsMatchIn(text)) {
            return if (text.trim() in listOf("no tannin", "no tannins", "none")) "None" else null
        }
        val occupied = BooleanArray(text.length)
        val found = mutableSetOf<String>()
        aliases.filterKeys { it.isNotBlank() }.entries.sortedByDescending { (if (it.value.contains(" to ")) 10000 else 0) + it.key.length }.forEach { entry ->
            val pattern = Regex("(?<![a-z])" + Regex.escape(entry.key.lowercase().replace('-', ' ')) + "(?![a-z])")
            pattern.findAll(text).forEach { match ->
                if (match.range.none { occupied[it] }) {
                    match.range.forEach { occupied[it] = true }
                    found += entry.value
                }
            }
        }
        return found.filter { it != "Unknown" && it != "Not applicable" }.singleOrNull()
    }
}
'''.replace('ENTRIES',entries)
(root/'app/src/main/java/com/sheldondesousa/uncork/data/knowledge/TanninLevels.kt').write_text(code)
