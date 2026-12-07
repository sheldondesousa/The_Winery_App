package com.sheldondesousa.uncork.data.profile

import com.sheldondesousa.uncork.data.knowledge.MissingData
import com.sheldondesousa.uncork.data.knowledge.TanninLevels
import android.content.Context
import androidx.room.Database
import androidx.room.Room
import androidx.room.RoomDatabase
import androidx.room.TypeConverters
import androidx.room.migration.Migration
import androidx.sqlite.db.SupportSQLiteDatabase

@Database(
    entities = [VarietyRegionProfile::class],
    version = 6,
    exportSchema = false,
)
@TypeConverters(StringListConverter::class)
abstract class VarietyRegionDatabase : RoomDatabase() {
    abstract fun varietyRegionProfileDao(): VarietyRegionProfileDao

    companion object {
        @Volatile
        private var instance: VarietyRegionDatabase? = null

        fun getInstance(context: Context): VarietyRegionDatabase =
            instance ?: synchronized(this) {
                instance ?: Room.databaseBuilder(
                    context.applicationContext,
                    VarietyRegionDatabase::class.java,
                    "variety-region-profiles.db",
                ).addMigrations(MIGRATION_1_2, MIGRATION_2_3, MIGRATION_3_4, MIGRATION_4_5, MIGRATION_5_6)
                    .build()
                    .also { instance = it }
            }

        internal val MIGRATION_5_6 = object : Migration(5, 6) {
            override fun migrate(db: SupportSQLiteDatabase) {
                val columns = listOf("country", "province", "variety", "body", "tannin", "acidity",
                    "generatedBy", "generatedAt", "source", "cachedWineName", "cachedWinery",
                    "cachedSuggestedPairing", "webSummary", "tanninOriginal")
                columns.forEach { column ->
                    db.execSQL("UPDATE VarietyRegionProfile SET `$column`='Unknown' WHERE `$column` IS NULL OR TRIM(`$column`) IN ('', '-')")
                }
                val values = mutableListOf<String>()
                db.query("SELECT DISTINCT flavorNotes FROM VarietyRegionProfile").use { cursor ->
                    while (cursor.moveToNext()) values += cursor.getString(0)
                }
                val converter = StringListConverter()
                values.forEach { value ->
                    val cleaned = converter.toJson(MissingData.list(if (MissingData.isKnown(value)) converter.fromJson(value) else emptyList()))
                    if (cleaned != value) db.execSQL("UPDATE VarietyRegionProfile SET flavorNotes=? WHERE flavorNotes=?", arrayOf(cleaned, value))
                }
            }
        }

        internal val MIGRATION_4_5 = object : Migration(4, 5) {
            override fun migrate(db: SupportSQLiteDatabase) {
                db.execSQL("ALTER TABLE VarietyRegionProfile ADD COLUMN tanninOriginal TEXT")
                db.execSQL("ALTER TABLE VarietyRegionProfile ADD COLUMN tanninLimitedEvidence INTEGER NOT NULL DEFAULT 0")
                db.execSQL("UPDATE VarietyRegionProfile SET tanninOriginal = tannin")
                val values = mutableListOf<String?>()
                db.query("SELECT DISTINCT tannin FROM VarietyRegionProfile").use { cursor ->
                    while (cursor.moveToNext()) values += if (cursor.isNull(0)) null else cursor.getString(0)
                }
                values.forEach { value ->
                    db.execSQL("UPDATE VarietyRegionProfile SET tannin=?, tanninLimitedEvidence=? WHERE tanninOriginal IS ?",
                        arrayOf<Any?>(TanninLevels.normalize(value), if (TanninLevels.limitedEvidence(value)) 1 else 0, value))
                }
            }
        }

        internal val MIGRATION_1_2 = object : Migration(1, 2) {
            override fun migrate(db: SupportSQLiteDatabase) {
                db.execSQL(
                    """
                    CREATE TABLE IF NOT EXISTS `VarietyRegionProfile_new` (
                        `country` TEXT NOT NULL,
                        `province` TEXT NOT NULL,
                        `variety` TEXT NOT NULL,
                        `body` TEXT,
                        `tannin` TEXT,
                        `acidity` TEXT,
                        `flavorNotes` TEXT NOT NULL,
                        `generatedBy` TEXT NOT NULL,
                        `generatedAt` TEXT NOT NULL,
                        `source` TEXT NOT NULL,
                        PRIMARY KEY(`country`, `province`, `variety`)
                    )
                    """.trimIndent(),
                )
                db.execSQL(
                    """
                    INSERT INTO `VarietyRegionProfile_new` (
                        `country`, `province`, `variety`, `body`, `tannin`, `acidity`,
                        `flavorNotes`, `generatedBy`, `generatedAt`, `source`
                    )
                    -- Version 1 stored no country. Preserve the row without inferring one.
                    SELECT
                        'Unknown', `province`, `variety`, `body`, `tannin`, `acidity`,
                        `flavorNotes`, `generatedBy`, `generatedAt`, `source`
                    FROM `VarietyRegionProfile`
                    """.trimIndent(),
                )
                db.execSQL("DROP TABLE `VarietyRegionProfile`")
                db.execSQL("ALTER TABLE `VarietyRegionProfile_new` RENAME TO `VarietyRegionProfile`")
            }
        }

        internal val MIGRATION_2_3 = object : Migration(2, 3) {
            override fun migrate(db: SupportSQLiteDatabase) {
                db.execSQL("ALTER TABLE `VarietyRegionProfile` ADD COLUMN `cachedWineName` TEXT")
                db.execSQL("ALTER TABLE `VarietyRegionProfile` ADD COLUMN `cachedWinery` TEXT")
                db.execSQL("ALTER TABLE `VarietyRegionProfile` ADD COLUMN `cachedSuggestedPairing` TEXT")
                db.execSQL("ALTER TABLE `VarietyRegionProfile` ADD COLUMN `webSummary` TEXT")
            }
        }

        /**
         * The saved profiles named two countries differently from the reviews database, Find and Chat ("US" and
         * "England" instead of "United States" and "United Kingdom"), so lookups missed them. Rename in place; if a
         * row already exists under the standard name (a saved web result), keep it and drop the old one.
         */
        internal val MIGRATION_3_4 = object : Migration(3, 4) {
            override fun migrate(db: SupportSQLiteDatabase) {
                db.execSQL("UPDATE OR IGNORE `VarietyRegionProfile` SET `country` = 'United States' WHERE `country` = 'US'")
                db.execSQL("UPDATE OR IGNORE `VarietyRegionProfile` SET `country` = 'United Kingdom' WHERE `country` = 'England'")
                db.execSQL("DELETE FROM `VarietyRegionProfile` WHERE `country` IN ('US', 'England')")
            }
        }
    }
}
