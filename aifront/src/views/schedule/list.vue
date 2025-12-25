<template>
  <Main title="日程管理">
    <el-card>
      <el-row :gutter="20" style="margin-bottom: 20px;">
        <el-col :span="6">
          <el-button type="primary" @click="showDialog = true">新建日程</el-button>
        </el-col>
        <el-col :span="18">
          <el-radio-group v-model="statusFilter" @change="loadSchedules">
            <el-radio-button label="">全部</el-radio-button>
            <el-radio-button label="pending">待办</el-radio-button>
            <el-radio-button label="completed">已完成</el-radio-button>
          </el-radio-group>
        </el-col>
      </el-row>

      <el-table :data="schedules" style="width: 100%;">
        <el-table-column prop="title" label="标题" />
        <el-table-column prop="priority_display" label="优先级" width="80">
          <template #default="scope">
            <el-tag :type="getPriorityType(scope.row.priority)">
              {{ scope.row.priority_display }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="status_display" label="状态" width="80">
          <template #default="scope">
            <el-tag :type="getStatusType(scope.row.status)">
              {{ scope.row.status_display }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="start_time" label="开始时间" width="180" />
        <el-table-column label="操作" width="200">
          <template #default="scope">
            <el-button v-if="scope.row.status === 1" size="small" type="success" @click="completeSchedule(scope.row.id)">
              完成
            </el-button>
            <el-button size="small" @click="viewSchedule(scope.row)">查看</el-button>
            <el-button size="small" type="danger" @click="deleteSchedule(scope.row.id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <Pagination
        :current-page="currentPage"
        :total="total"
        @current-change="onCurrentChange"
      />
    </el-card>

    <!-- 新增对话框 -->
    <el-dialog v-model="showDialog" title="新建日程" width="50%">
      <el-form :model="form" label-width="100px">
        <el-form-item label="标题">
          <el-input v-model="form.title" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="form.description" type="textarea" :rows="3" />
        </el-form-item>
        <el-form-item label="优先级">
          <el-select v-model="form.priority">
            <el-option label="低" :value="1" />
            <el-option label="中" :value="2" />
            <el-option label="高" :value="3" />
          </el-select>
        </el-form-item>
        <el-form-item label="开始时间">
          <el-date-picker v-model="form.start_time" type="datetime" value-format="YYYY-MM-DD HH:mm:ss" />
        </el-form-item>
        <el-form-item label="结束时间">
          <el-date-picker v-model="form.end_time" type="datetime" value-format="YYYY-MM-DD HH:mm:ss" />
        </el-form-item>
        <el-form-item label="提醒">
          <el-switch v-model="form.is_reminder" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showDialog = false">取消</el-button>
        <el-button type="primary" @click="submitSchedule">提交</el-button>
      </template>
    </el-dialog>

    <!-- 查看详情对话框 -->
    <el-dialog v-model="viewDialog" title="日程详情" width="50%">
      <el-descriptions :column="1" border v-if="currentSchedule">
        <el-descriptions-item label="标题">{{ currentSchedule.title }}</el-descriptions-item>
        <el-descriptions-item label="描述">{{ currentSchedule.description || '无' }}</el-descriptions-item>
        <el-descriptions-item label="优先级">
          <el-tag :type="getPriorityType(currentSchedule.priority)">
            {{ currentSchedule.priority_display }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag :type="getStatusType(currentSchedule.status)">
            {{ currentSchedule.status_display }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="开始时间">{{ currentSchedule.start_time }}</el-descriptions-item>
        <el-descriptions-item label="结束时间">{{ currentSchedule.end_time || '无' }}</el-descriptions-item>
        <el-descriptions-item label="完成时间">{{ currentSchedule.completed_at || '未完成' }}</el-descriptions-item>
      </el-descriptions>
    </el-dialog>
  </Main>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { ElMessage, ElMessageBox } from 'element-plus';
import Main from '@/components/Main.vue';
import Pagination from '@/components/Pagination.vue';
import scheduleHttp from '@/api/scheduleHttp';

const schedules = ref([]);
const currentPage = ref(1);
const total = ref(0);
const statusFilter = ref('');
const showDialog = ref(false);
const viewDialog = ref(false);
const currentSchedule = ref(null);

const form = ref({
  title: '',
  description: '',
  priority: 2,
  start_time: '',
  end_time: '',
  is_reminder: false
});

const loadSchedules = async () => {
  try {
    const res = await scheduleHttp.getSchedules(statusFilter.value, currentPage.value);
    schedules.value = res.results;
    total.value = res.count;
  } catch (error) {
    ElMessage.error('加载失败：' + error);
  }
};

const submitSchedule = async () => {
  try {
    // 表单验证
    if (!form.value.title) {
      ElMessage.warning('请输入标题');
      return;
    }
    if (!form.value.start_time) {
      ElMessage.warning('请选择开始时间');
      return;
    }
    
    await scheduleHttp.createSchedule(form.value);
    ElMessage.success('创建成功');
    showDialog.value = false;
    // 重置表单
    form.value = {
      title: '',
      description: '',
      priority: 2,
      start_time: '',
      end_time: '',
      is_reminder: false
    };
    loadSchedules();
  } catch (error) {
    ElMessage.error('创建失败：' + error);
  }
};

const completeSchedule = async (id) => {
  try {
    await scheduleHttp.completeSchedule(id);
    ElMessage.success('已标记完成');
    loadSchedules();
  } catch (error) {
    ElMessage.error('操作失败：' + error);
  }
};

const viewSchedule = (schedule) => {
  currentSchedule.value = schedule;
  viewDialog.value = true;
};

const deleteSchedule = async (id) => {
  try {
    await ElMessageBox.confirm('确定删除该日程吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    });
    await scheduleHttp.deleteSchedule(id);
    ElMessage.success('删除成功');
    loadSchedules();
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败：' + error);
    }
  }
};

const getPriorityType = (priority) => {
  const map = { 1: 'info', 2: '', 3: 'danger' };
  return map[priority] || '';
};

const getStatusType = (status) => {
  const map = { 1: 'warning', 2: 'success', 3: 'info' };
  return map[status] || '';
};

const onCurrentChange = (page) => {
  currentPage.value = page;
  loadSchedules();
};

onMounted(() => {
  loadSchedules();
});
</script>
