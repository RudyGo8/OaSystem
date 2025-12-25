<template>
  <div class="knowledge-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>知识库管理</span>
          <el-button type="primary" @click="showUploadDialog = true">
            <el-icon><Upload /></el-icon>
            上传文档
          </el-button>
        </div>
      </template>

      <el-table :data="knowledgeList" style="width: 100%">
        <el-table-column prop="title" label="文档标题" width="300" />
        <el-table-column prop="file_type" label="文件类型" width="120" />
        <el-table-column prop="created_at" label="上传时间" width="200">
          <template #default="scope">
            {{ formatTime(scope.row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="内容预览">
          <template #default="scope">
            <div class="content-preview">
              {{ scope.row.content.substring(0, 100) }}...
            </div>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="150">
          <template #default="scope">
            <el-button type="primary" size="small" @click="viewDetail(scope.row)">
              查看
            </el-button>
            <el-button type="danger" size="small" @click="deleteKnowledge(scope.row.id)">
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 上传对话框 -->
    <el-dialog v-model="showUploadDialog" title="上传知识库文档" width="500px">
      <el-form :model="uploadForm" label-width="80px">
        <el-form-item label="文档标题">
          <el-input v-model="uploadForm.title" placeholder="留空则使用文件名" />
        </el-form-item>
        <el-form-item label="选择文件">
          <el-upload
            ref="uploadRef"
            :auto-upload="false"
            :limit="1"
            :on-change="handleFileChange"
            accept=".txt,.pdf,.doc,.docx"
          >
            <el-button type="primary">选择文件</el-button>
            <template #tip>
              <div class="el-upload__tip">
                支持 txt、pdf、doc、docx 格式，单个文件不超过 10MB
              </div>
            </template>
          </el-upload>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showUploadDialog = false">取消</el-button>
        <el-button type="primary" @click="handleUpload" :loading="uploading">
          上传
        </el-button>
      </template>
    </el-dialog>

    <!-- 查看详情对话框 -->
    <el-dialog v-model="showDetailDialog" title="文档详情" width="800px">
      <div v-if="currentKnowledge">
        <h3>{{ currentKnowledge.title }}</h3>
        <p><strong>文件类型：</strong>{{ currentKnowledge.file_type }}</p>
        <p><strong>上传时间：</strong>{{ formatTime(currentKnowledge.created_at) }}</p>
        <el-divider />
        <div class="content-detail">
          {{ currentKnowledge.content }}
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Upload } from '@element-plus/icons-vue'
import { useAuthStore } from '@/stores/auth'
import { formatDateTime } from '@/utils/timeFormatter'

const authStore = useAuthStore()
const knowledgeList = ref([])
const showUploadDialog = ref(false)
const showDetailDialog = ref(false)
const currentKnowledge = ref(null)
const uploading = ref(false)
const uploadRef = ref(null)

const uploadForm = ref({
  title: '',
  file: null
})

// 加载知识库列表
const loadKnowledgeList = async () => {
  try {
    const response = await fetch('http://127.0.0.1:8000/llm/knowledge', {
      headers: {
        'Authorization': `JWT ${authStore.token}`
      }
    })
    
    if (response.ok) {
      knowledgeList.value = await response.json()
    } else {
      ElMessage.error('加载知识库失败')
    }
  } catch (error) {
    console.error('加载知识库失败:', error)
    ElMessage.error('加载知识库失败')
  }
}

// 文件选择变化
const handleFileChange = (file) => {
  uploadForm.value.file = file.raw
}

// 上传文档
const handleUpload = async () => {
  if (!uploadForm.value.file) {
    ElMessage.warning('请选择文件')
    return
  }

  uploading.value = true
  const formData = new FormData()
  formData.append('file', uploadForm.value.file)
  if (uploadForm.value.title) {
    formData.append('title', uploadForm.value.title)
  }

  try {
    const response = await fetch('http://127.0.0.1:8000/llm/knowledge', {
      method: 'POST',
      headers: {
        'Authorization': `JWT ${authStore.token}`
      },
      body: formData
    })

    if (response.ok) {
      ElMessage.success('上传成功')
      showUploadDialog.value = false
      uploadForm.value = { title: '', file: null }
      if (uploadRef.value) {
        uploadRef.value.clearFiles()
      }
      await loadKnowledgeList()
    } else {
      const error = await response.json()
      ElMessage.error(error.error || '上传失败')
    }
  } catch (error) {
    console.error('上传失败:', error)
    ElMessage.error('上传失败')
  } finally {
    uploading.value = false
  }
}

// 查看详情
const viewDetail = (knowledge) => {
  currentKnowledge.value = knowledge
  showDetailDialog.value = true
}

// 删除文档
const deleteKnowledge = async (id) => {
  try {
    await ElMessageBox.confirm('确定要删除这个文档吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })

    const response = await fetch(`http://127.0.0.1:8000/llm/knowledge/${id}`, {
      method: 'DELETE',
      headers: {
        'Authorization': `JWT ${authStore.token}`
      }
    })

    if (response.ok || response.status === 204) {
      ElMessage.success('删除成功')
      await loadKnowledgeList()
    } else {
      ElMessage.error('删除失败')
    }
  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除失败:', error)
      ElMessage.error('删除失败')
    }
  }
}

// 格式化时间
const formatTime = (time) => {
  return formatDateTime(time)
}

onMounted(() => {
  loadKnowledgeList()
})
</script>

<style scoped>
.knowledge-container {
  padding: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.content-preview {
  color: #666;
  font-size: 14px;
  line-height: 1.5;
}

.content-detail {
  max-height: 500px;
  overflow-y: auto;
  white-space: pre-wrap;
  line-height: 1.8;
  padding: 10px;
  background-color: #f5f5f5;
  border-radius: 4px;
}
</style>
