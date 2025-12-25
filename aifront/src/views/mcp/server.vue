<template>
  <div class="mcp-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>MCP 服务管理</span>
          <el-button type="primary" @click="showAddDialog = true">
            <el-icon><Plus /></el-icon>
            添加服务
          </el-button>
        </div>
      </template>

      <el-table :data="mcpServers" style="width: 100%">
        <el-table-column prop="name" label="服务名称" width="200" />
        <el-table-column prop="url" label="服务地址" width="300" />
        <el-table-column prop="status" label="状态" width="120">
          <template #default="scope">
            <el-tag :type="scope.row.status === 'active' ? 'success' : 'danger'">
              {{ scope.row.status === 'active' ? '运行中' : '已停止' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="description" label="描述" />
        <el-table-column label="操作" width="250">
          <template #default="scope">
            <el-button 
              :type="scope.row.status === 'active' ? 'warning' : 'success'" 
              size="small" 
              @click="toggleStatus(scope.row)"
            >
              {{ scope.row.status === 'active' ? '停止' : '启动' }}
            </el-button>
            <el-button type="primary" size="small" @click="testConnection(scope.row)">
              测试
            </el-button>
            <el-button type="danger" size="small" @click="deleteServer(scope.row.id)">
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 添加服务对话框 -->
    <el-dialog v-model="showAddDialog" title="添加 MCP 服务" width="500px">
      <el-form :model="serverForm" label-width="100px">
        <el-form-item label="服务名称">
          <el-input v-model="serverForm.name" placeholder="例如：Weather API" />
        </el-form-item>
        <el-form-item label="服务地址">
          <el-input v-model="serverForm.url" placeholder="例如：http://localhost:3000" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input 
            v-model="serverForm.description" 
            type="textarea" 
            :rows="3"
            placeholder="服务功能描述"
          />
        </el-form-item>
        <el-form-item label="API Key">
          <el-input 
            v-model="serverForm.api_key" 
            placeholder="可选"
            type="password"
            show-password
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showAddDialog = false">取消</el-button>
        <el-button type="primary" @click="addServer">添加</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import { useAuthStore } from '@/stores/auth'

const authStore = useAuthStore()
const mcpServers = ref([])
const showAddDialog = ref(false)

const serverForm = ref({
  name: '',
  url: '',
  description: '',
  api_key: ''
})

// 加载 MCP 服务列表
const loadServers = async () => {
  try {
    const response = await fetch('http://127.0.0.1:8000/mcp/servers', {
      headers: {
        'Authorization': `JWT ${authStore.token}`
      }
    })
    
    if (response.ok) {
      mcpServers.value = await response.json()
    } else {
      ElMessage.error('加载服务列表失败')
    }
  } catch (error) {
    console.error('加载服务列表失败:', error)
    ElMessage.error('加载服务列表失败')
  }
}

// 添加服务
const addServer = async () => {
  if (!serverForm.value.name || !serverForm.value.url) {
    ElMessage.warning('请填写服务名称和地址')
    return
  }

  try {
    const response = await fetch('http://127.0.0.1:8000/mcp/servers', {
      method: 'POST',
      headers: {
        'Authorization': `JWT ${authStore.token}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify(serverForm.value)
    })

    if (response.ok) {
      ElMessage.success('添加成功')
      showAddDialog.value = false
      serverForm.value = { name: '', url: '', description: '', api_key: '' }
      await loadServers()
    } else {
      const error = await response.json()
      ElMessage.error(error.error || '添加失败')
    }
  } catch (error) {
    console.error('添加失败:', error)
    ElMessage.error('添加失败')
  }
}

// 切换状态
const toggleStatus = async (server) => {
  const newStatus = server.status === 'active' ? 'inactive' : 'active'
  
  try {
    const response = await fetch(`http://127.0.0.1:8000/mcp/servers/${server.id}/status`, {
      method: 'PUT',
      headers: {
        'Authorization': `JWT ${authStore.token}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({ status: newStatus })
    })

    if (response.ok) {
      ElMessage.success(newStatus === 'active' ? '已启动' : '已停止')
      await loadServers()
    } else {
      ElMessage.error('操作失败')
    }
  } catch (error) {
    console.error('操作失败:', error)
    ElMessage.error('操作失败')
  }
}

// 测试连接
const testConnection = async (server) => {
  try {
    const response = await fetch(`http://127.0.0.1:8000/mcp/servers/${server.id}/test`, {
      method: 'POST',
      headers: {
        'Authorization': `JWT ${authStore.token}`
      }
    })

    if (response.ok) {
      const result = await response.json()
      ElMessage.success(result.message || '连接成功')
    } else {
      ElMessage.error('连接失败')
    }
  } catch (error) {
    console.error('连接失败:', error)
    ElMessage.error('连接失败')
  }
}

// 删除服务
const deleteServer = async (id) => {
  try {
    await ElMessageBox.confirm('确定要删除这个服务吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })

    const response = await fetch(`http://127.0.0.1:8000/mcp/servers/${id}`, {
      method: 'DELETE',
      headers: {
        'Authorization': `JWT ${authStore.token}`
      }
    })

    if (response.ok || response.status === 204) {
      ElMessage.success('删除成功')
      await loadServers()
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

onMounted(() => {
  loadServers()
})
</script>

<style scoped>
.mcp-container {
  padding: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
