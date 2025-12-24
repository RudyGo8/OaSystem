<script setup name="staff_list">
import Main from "@/components/Main.vue";
import { ref, onMounted, reactive, watch } from "vue";
import timeFormatter from "@/utils/timeFormatter.js";
import Pagination from "@/components/Pagination.vue";
import staffHttp from "@/api/staffHttp";
import { ElMessage } from "element-plus";
import Dialog from "@/components/Dialog.vue";

let dialogVisible = ref(false);
let staffForm = reactive({
  status: 1,
});
let staffs = ref([]);
let pagination = reactive({
  page: 1,
  total: 0,
});

let page_size = ref(2);
let handleIndex = 0;

async function fetchStaffList(page, page_size) {
  try {
    // 获取员工列表
    let data = await staffHttp.getStaffList(page, page_size);
    pagination.total = data.count;
    staffs.value = data.results;
  } catch (detail) {
    ElMessage.error(detail);
  }
}

onMounted(async () => {
  fetchStaffList(1, page_size.value);
});
// 监听分页
watch(
  () => pagination.page,
  async function (value) {
    fetchStaffList(value, page_size.value);
  }
);
//监听选择器页数码选择
watch(page_size, function (value) {
  if (pagination.page == 1) {
    fetchStaffList(1, value);
  } else {
    pagination.page = 1;
  }
});

const onEditDialog = (index) => {
  handleIndex = index;
  dialogVisible.value = true;
  let staff = staffs.value[index];
  staffForm.status = staff.status;
};
const onSUbmitEditStaff = async () => {
  let staff = staffs.value[handleIndex];
  try {
    let newstaff = await staffHttp.updateStaffStatus(staff.uid, staffForm.status);
    ElMessage.success("员工状态修改成功！");
    dialogVisible.value = false;
    staffs.value.splice(handleIndex, 1, newstaff);
  } catch (detail) {
    ElMessage.error(detail);
  }
};
</script>

<template>
  <Dialog title="修改员工状态" v-model="dialogVisible" @submit="onSUbmitEditStaff">
    <el-form :model="staffform">
      <el-form-item label="状态" prop="title">
        <el-radio-group v-model="staffForm.status" class="ml-4">
          <el-radio :value="1">激活</el-radio>
          <el-radio :value="3">锁定</el-radio>
        </el-radio-group>
      </el-form-item>
    </el-form>
  </Dialog>
  <Main title="员工列表">
    <el-card>
      <el-table :data="staffs" style="width: 100%">
        <el-table-column label="序号">
          <template #default="scope">
            {{ scope.$index + 1 }}
          </template>
        </el-table-column>
        <el-table-column prop="realname" label="姓名"></el-table-column>
        <el-table-column prop="email" label="邮箱"></el-table-column>
        <el-table-column label="入职时间">
          <template #default="scope">
            {{ timeFormatter.stringFromDateTime(scope.row.date_joined) }}
          </template>
        </el-table-column>
        <el-table-column prop="department.name" label="部门"></el-table-column>
        <el-table-column label="状态">
          <template #default="scope">
            <el-tag v-if="scope.row.status == 1">正常</el-tag>
            <el-tag v-else-if="scope.row.status == 2">未激活</el-tag>
            <el-tag v-else>已锁定</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作">
          <template #default="scope">
            <el-button type="primary" size="mini" icon="Edit" circle @click="onEditDialog(scope.$index)"></el-button>
          </template>
        </el-table-column>
      </el-table>
      <template #footer>
        <div style="display: flex; justify-content: space-between">
          <el-form-item label="每页：">
            <el-select v-model="page_size" size="small" style="width: 60px">
              <el-option select label="10条/页" :value="1" />
              <el-option label="20条/页" :value="2" />
            </el-select>
          </el-form-item>
          <el-pagination background layout="prev, pager, next" :total="pagination.total" v-model:currentPage="pagination.page" :page-size="page_size" />
        </div>
      </template>
    </el-card>
  </Main>
</template>

<style scoped></style>
