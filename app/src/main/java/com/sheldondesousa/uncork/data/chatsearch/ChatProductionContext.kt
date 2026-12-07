package com.sheldondesousa.uncork.data.chatsearch

import com.sheldondesousa.uncork.data.knowledge.WineProduction
import org.json.JSONArray
import org.json.JSONObject

/** Render a verified production hit with its recorded ancestor steps; never broaden the vector search. */
internal object ChatProductionContext {
    fun enrich(production: WineProduction, verified: JSONObject): JSONObject {
        val output = JSONObject(verified.toString()) // Do not change the cached raw record or its fingerprint.
        if (verified.optString("country") != production.country) return output
        val grape = production.grape(verified.optString("grape")) ?: return output
        val place = verified.optJSONObject("record")?.optString("place") ?: return output
        val path = production.pathTo(grape, place) ?: return output
        val resolved = production.resolve(grape, place)
        if (resolved.facts.isEmpty()) return output
        val facts = JSONObject()
        resolved.facts.forEach { step ->
            facts.put(step.key, JSONObject().put("value", step.value).put("status", step.status)
                .put("from_place", step.from).put("inherited", step.inherited))
        }
        output.getJSONObject("record").put("facts", facts).put("sources", JSONArray(resolved.sources))
        output.put("production_scope", "Recorded steps for $place, including parent-place facts where this region has no override.")
        output.put("supporting_record_ids", JSONArray(path.mapNotNull { parent -> grape.records.firstOrNull { it.place == parent }?.id }))
        return output
    }
}
