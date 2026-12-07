package com.sheldondesousa.uncork.data.chatsearch

import org.json.JSONArray
import org.json.JSONObject
import java.math.BigDecimal
import java.security.MessageDigest

/** Matches the builder's fingerprint(): changes to any source field invalidate the match. */
internal object ChatSourceFingerprint {
    fun of(value: Any?): String {
        val digest = MessageDigest.getInstance("SHA-256")
        fun token(text: String) {
            val bytes = text.toByteArray(Charsets.UTF_8)
            digest.update("${bytes.size}:".toByteArray(Charsets.UTF_8))
            digest.update(bytes)
        }
        fun visit(item: Any?) {
            when {
                item == null || item === JSONObject.NULL -> token("null")
                item is JSONObject -> {
                    val keys = item.keys().asSequence().toList().sorted()
                    token("object"); token(keys.size.toString())
                    keys.forEach { token(it); visit(item.get(it)) }
                }
                item is JSONArray -> {
                    token("array"); token(item.length().toString())
                    for (i in 0 until item.length()) visit(item.get(i))
                }
                item is Boolean -> { token("bool"); token(item.toString()) }
                item is Number -> { token("number"); token(BigDecimal(item.toString()).stripTrailingZeros().toPlainString()) }
                else -> { token("string"); token(item.toString()) }
            }
        }
        visit(value)
        return digest.digest().joinToString("") { "%02x".format(it) }
    }
}
