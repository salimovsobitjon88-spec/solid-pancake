package uz.focusguard.limit

import java.net.URLDecoder

/** Kattalar uchun saytlar va qidiruv so'rovlarini manzil bo'yicha aniqlaydi. */
object Adult {
    private val hostParts = listOf(
        "porn", "xvideos", "xnxx", "xhamster", "redtube", "youporn", "brazzers", "xvideo",
        "hentai", "spankbang", "chaturbate", "stripchat", "bongacams", "livejasmin", "onlyfans",
        "rule34", "xxx", "eporner", "tnaflix", "beeg", "sexvideo", "sexvid", "seks"
    )
    private val words = setOf(
        "sex", "sexy", "seks", "porn", "porno", "pornuha", "xxx", "hentai", "nude", "nudes",
        "секс", "порно", "порнуха", "эротика", "erotik", "erotika"
    )

    private val strong = setOf("sex", "seks", "porn", "porno", "pornuha", "xxx", "hentai", "секс", "порно", "порнуха")
    private val separator = Regex("[^\\p{L}0-9]+")

    /** Matndagi taqiqlangan so'zlar soni. */
    fun count(text: String) = text.lowercase().split(separator).count { word ->
        word in strong || listOf("porn", "xvideos", "xnxx", "xhamster", "порн").any { it in word }
    }

    fun matches(raw: String): Boolean {
        val url = runCatching { URLDecoder.decode(raw.trim(), "UTF-8") }.getOrDefault(raw.trim()).lowercase()
        if (url.isEmpty()) return false
        val rest = url.removePrefix("https://").removePrefix("http://")
        val host = rest.substringBefore('/').substringBefore('?')
        if (' ' !in host && '.' in host && hostParts.any { it in host }) return true
        return url.split(Regex("[^\\p{L}0-9]+")).any { it in words }
    }
}
