package com.sheldondesousa.uncork.data.reviews

/** Separate assets and install locations prevent Chat's reduced catalogue from replacing Ask's. */
enum class WineReviewDataset(
    internal val assetName: String,
    internal val directory: String,
    internal val expectedCount: Long,
    internal val sha256: String? = null,
) {
    Original("wine_reviews.db", "wine-reviews", 119_030L),
    ChatFull("wine_reviews.db", "wine-reviews-chat-full", 119_030L,
        "b41c8800cf12a453f8af6ad52e3442a05cb8695618f9d66eba456d8c0ceea22e"),
    ChatBalanced("wine_reviews_chat.db", "wine-reviews-chat", 23_881L,
        "f6087b3520b2c26edc114cbdf7242a9395ce49128de194409ba1b3422551626a"),
}
