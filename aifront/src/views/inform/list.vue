<script setup name="inform_list">
import Main from "@/components/Main.vue";
import Dialog from "@/components/Dialog.vue";
import Pagination from "@/components/Pagination.vue";
import { ref, reactive, onMounted } from "vue";
import timeFormatter from "@/utils/timeFormatter";
import { onBeforeUnmount, shallowRef } from "vue";
import staffHttp from "@/api/staffHttp";
import { useAuthStore } from "@/stores/auth";
import { ElMessage } from "element-plus";
import informHttp from "@/api/informHttp";

const authStore = useAuthStore()

let informs = ref([]);
let pagenation = reactive({
  total: 0,
  page: 1,
});
let dialogVisible = ref(false)
let handleIndex = 0


const onShowDialog = (index) => {
  handleIndex = index
  dialogVisible.value = true
};

const onDeleteInform = async() => {
  try {
    let inform = informs.value[handleIndex]
    await informHttp.deleteInform(inform.id)
    informs.value.splice(handleIndex, 1)
    ElMessage.success('通知删除成功！')
    dialogVisible.value = false
  }catch(detail){
    // console.log('i am error!')
    ElMessage.error(detail)
  }
}

onMounted(async () => {
  try {
    let informs_data = await informHttp.getInformList(1);
    pagenation.total = informs_data.count;
    informs.value = informs_data.results;
  } catch (detail) {
    ElMessage.error(detail);
  }
});


</script>

<template>
  <Dialog v-model="dialogVisible" title="提示" @submit="onDeleteInform">
    <span>你确定要删除这篇通知吗？</span>
  </Dialog>
  <Main title="通知列表">
    <el-card>
      <el-table :data="informs" style="width: 100%">
        <el-table-column label="标题">
          <template #default="scope">
            <el-badge v-if="scope.row.inform_reads.length == 0" is-dot class="item">
              <RouterLink :to="{ name: 'inform_detail', params: { pk: scope.row.id } }">
                {{ scope.row.title }}
              </RouterLink>
             </el-badge> 
             <RouterLink v-else :to="{ name: 'inform_detail', params: { pk: scope.row.id } }">
                {{ scope.row.title }}
              </RouterLink>
          </template>
        </el-table-column>
        <el-table-column label="发起者">
          <template #default="scope">
            {{ "【" + scope.row.author.department.name + "】" + scope.row.author.realname }}
          </template>
        </el-table-column>
        <el-table-column label="发布时间">
          <template #default="scope">
            {{ timeFormatter.stringFromDateTime(scope.row.create_time) }}
          </template>
        </el-table-column>
        <el-table-column label="部门可见">
          <template #default="scope">
            <el-tag type="success" v-if="scope.row.public">公开</el-tag>
            <el-tag type="info" v-for="department in scope.row.departments" :key="department.name">{{ department.name }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作">
          <template #default="scope">
            <el-button v-if="scope.row.author.id == authStore.user.id" @click="onShowDialog(scope.$index)" type="danger" icon="Delete" />
            <el-button v-else disabled type="default">无</el-button>
          </template>
        </el-table-column>
      </el-table>
      <template #footer>
        <!-- 使用封装组件 -->
        <Pagination v-model="pagenation.page" :total="pagenation.total"></Pagination>
      </template>
    </el-card>
  </Main>
</template>

<style scoped>
.el-tag{
  margin-right: 5px;
}
.el-badge{
  margin-right: 4px;
  margin-top: 4px;
}
</style>
