package com.sheldondesousa.uncork.data.reviews

/** Separate assets and install locations prevent Chat's reduced catalogue from replacing Ask's. */
enum class WineReviewDataset(
    internal val assetName: String,
    internal val directory: String,
    internal val expectedCount: Long,
    internal val sha256: String? = null,
) {
    Original("wine_reviews.db", "wine-reviews", 119_030L),
    ChatBalanced("wine_reviews_chat.db", "wine-reviews-chat", 23_881L,
        "c7fb4b9dc47f32e866af2b4490f37882dd48f3c5da1f299da546f9fcdec71bb3"),
}
