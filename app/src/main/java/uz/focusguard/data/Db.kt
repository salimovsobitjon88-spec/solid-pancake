package uz.focusguard.data

import android.content.Context
import androidx.room.*
import kotlinx.coroutines.flow.Flow

@Entity(tableName = "tasks")
data class TaskEntity(
    @PrimaryKey(autoGenerate = true) val id: Long = 0,
    val title: String,
    val timeMillis: Long,
    val daily: Boolean = false,
    val alarm: Boolean = true,
    val doneDay: String? = null
)

@Entity(tableName = "transactions")
data class TxEntity(
    @PrimaryKey(autoGenerate = true) val id: Long = 0,
    val income: Boolean,
    val amount: Long,
    val category: String,
    val note: String,
    val dateMillis: Long
)

@Entity(tableName = "diary")
data class DiaryEntity(
    @PrimaryKey val date: String,
    val title: String,
    val text: String,
    val strokes: String,
    val pngPath: String,
    val grid: Boolean,
    val updatedAt: Long
)

@Dao
interface TaskDao {
    @Query("SELECT * FROM tasks ORDER BY timeMillis") fun all(): Flow<List<TaskEntity>>
    @Query("SELECT * FROM tasks") suspend fun list(): List<TaskEntity>
    @Query("SELECT * FROM tasks WHERE id = :id") suspend fun get(id: Long): TaskEntity?
    @Upsert suspend fun upsert(t: TaskEntity): Long
    @Delete suspend fun delete(t: TaskEntity)
}

@Dao
interface TxDao {
    @Query("SELECT * FROM transactions ORDER BY dateMillis DESC, id DESC") fun all(): Flow<List<TxEntity>>
    @Insert suspend fun insert(t: TxEntity)
    @Query("SELECT * FROM transactions") suspend fun list(): List<TxEntity>
    @Upsert suspend fun put(t: TxEntity)
    @Delete suspend fun delete(t: TxEntity)
}

@Dao
interface DiaryDao {
    @Query("SELECT * FROM diary ORDER BY date DESC") fun all(): Flow<List<DiaryEntity>>
    @Query("SELECT * FROM diary WHERE date = :date") suspend fun get(date: String): DiaryEntity?
    @Upsert suspend fun upsert(d: DiaryEntity)
    @Query("SELECT * FROM diary") suspend fun list(): List<DiaryEntity>
}

@Database(entities = [TaskEntity::class, TxEntity::class, DiaryEntity::class], version = 1, exportSchema = false)
abstract class AppDatabase : RoomDatabase() {
    abstract fun tasks(): TaskDao
    abstract fun tx(): TxDao
    abstract fun diary(): DiaryDao

    companion object {
        fun create(context: Context): AppDatabase =
            Room.databaseBuilder(context, AppDatabase::class.java, "focusguard.db").build()
    }
}
