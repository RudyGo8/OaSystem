<template>
  <Main title="我的工作日志">
    <el-card>
      <el-button type="primary" @click="showDialog = true">撰写日志</el-button>
      
      <el-table :data="logs" style="width: 100%; margin-top: 20px;">
        <el-table-column prop="log_date" label="日期" width="120" />
        <el-table-column prop="log_type_display" label="类型" width="80" />
        <el-table-column prop="title" label="标题" />
        <el-table-column prop="created_at" label="创建时间" width="180" />
        <el-table-column label="操作" width="150">
          <template #default="scope">
            <el-button size="small" @click="viewLog(scope.row)">查看</el-button>
            <el-button size="small" type="danger" @click="deleteLog(scope.row.id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <Pagination
        :current-page="currentPage"
        :total="total"
        @current-change="onCurrentChange"
      />
    </el-card>

    <!-- 新增/编辑对话框 -->
    <el-dialog v-model="showDialog" :title="editMode ? '编辑日志' : '撰写日志'" width="60%">
      <el-form :model="form" label-width="100px">
        <el-form-item label="日志类型">
          <el-select v-model="form.log_type">
            <el-option label="日报" :value="1" />
            <el-option label="周报" :value="2" />
            <el-option label="月报" :value="3" />
          </el-select>
        </el-form-item>
        <el-form-item label="日期">
          <el-date-picker v-model="form.log_date" type="date" value-format="YYYY-MM-DD" />
        </el-form-item>
        <el-form-item label="标题">
          <el-input v-model="form.title" />
        </el-form-item>
        <el-form-item label="工作内容">
          <el-input v-model="form.content" type="textarea" :rows="4" />
        </el-form-item>
        <el-form-item label="工作总结">
          <el-input v-model="form.summary" type="textarea" :rows="3" />
        </el-form-item>
        <el-form-item label="明日计划">
          <el-input v-model="form.plan" type="textarea" :rows="3" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showDialog = false">取消</el-button>
        <el-button type="primary" @click="submitLog">提交</el-button>
      </template>
    </el-dialog>

    <!-- 查看详情对话框 -->
    <el-dialog v-model="viewDialog" title="日志详情" width="60%">
      <el-descriptions :column="1" border v-if="currentLog">
        <el-descriptions-item label="类型">{{ currentLog.log_type_display }}</el-descriptions-item>
        <el-descriptions-item label="日期">{{ currentLog.log_date }}</el-descriptions-item>
        <el-descriptions-item label="标题">{{ currentLog.title }}</el-descriptions-item>
        <el-descriptions-item label="工作内容">{{ currentLog.content }}</el-descriptions-item>
        <el-descriptions-item label="工作总结">{{ currentLog.summary || '无' }}</el-descriptions-item>
        <el-descriptions-item label="明日计划">{{ currentLog.plan || '无' }}</el-descriptions-item>
      </el-descriptions>
    </el-dialog>
  </Main>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { ElMessage, ElMessageBox } from 'element-plus';
import Main from '@/components/Main.vue';
import Pagination from '@/components/Pagination.vue';
import worklogHttp from '@/api/worklogHttp';

const logs = ref([]);
const currentPage = ref(1);
const total = ref(0);
const showDialog = ref(false);
const viewDialog = ref(false);
const editMode = ref(false);
const currentLog = ref(null);

const form = ref({
  log_type: 1,
  log_date: new Date().toISOString().split('T')[0],
  title: '',
  content: '',
  summary: '',
  plan: ''
});

const loadLogs = async () => {
  try {
    const res = await worklogHttp.getWorkLogs('my', currentPage.value);
    logs.value = res.results;
    total.value = res.count;
  } catch (error) {
    ElMessage.error('加载失败：' + error);
  }
};

const submitLog = async () => {
  try {
    // 表单验证
    if (!form.value.title) {
      ElMessage.warning('请输入标题');
      return;
    }
    if (!form.value.content) {
      ElMessage.warning('请输入工作内容');
      return;
    }
    
    if (editMode.value) {
      await worklogHttp.updateWorkLog(currentLog.value.id, form.value);
      ElMessage.success('更新成功');
    } else {
      await worklogHttp.createWorkLog(form.value);
      ElMessage.success('提交成功');
    }
    showDialog.value = false;
    // 重置表单
    form.value = {
      log_type: 1,
      log_date: new Date().toISOString().split('T')[0],
      title: '',
      content: '',
      summary: '',
      plan: ''
    };
    loadLogs();
  } catch (error) {
    ElMessage.error('操作失败：' + error);
  }
};

const viewLog = (log) => {
  currentLog.value = log;
  viewDialog.value = true;
};

const deleteLog = async (id) => {
  try {
    await ElMessageBox.confirm('确定删除该日志吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    });
    await worklogHttp.deleteWorkLog(id);
    ElMessage.success('删除成功');
    loadLogs();
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败：' + error);
    }
  }
};

const onCurrentChange = (page) => {
  currentPage.value = page;
  loadLogs();
};

onMounted(() => {
  loadLogs();
});
</script>
