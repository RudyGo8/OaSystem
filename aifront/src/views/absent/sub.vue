<script setup name="subabsent">
import PageHeader from "@/components/PageHeader.vue";
import absenthttp from "@/api/absenthttp.js";
import { reactive, ref, onMounted } from "vue";
import { ElMessage } from "element-plus";
import timeFormatter from "@/utils/timeFormatter";
import Main from "@/components/Main.vue";
import Pagination from "@/components/Pagination.vue";
import Dialog from "@/components/Dialog.vue";

// ref对象需要absents.value处理
const absents = ref([]);
const dialgovisible = ref(false);
let pagination = reactive({
  total: 0,
  page: 1,
});
let absentform = reactive({
  status: 2,
  response_content: "",
});

let rules = reactive({
  status: [{ require: true, message: "请选择处理结果！", trigger: "change" }],
  response_content: [
    { require: true, message: "请输入理由！", trigger: "blur" },
  ],
});

let absentformref = ref();
let handleIndex = null;

onMounted(async () => {
  try {
    let data = await absenthttp.getSubAbsents();
    pagination.page = data.count;
    absents.value = data.results;
  } catch (detail) {
    ElMessage.error(detail);
  }
});

const onShowDialog = (index) => {
  absentform.status = 2;
  absentform.response_content = "";
  dialgovisible.value = true;
  handleIndex = index;
};

const onSubmitabsent = () => {
  absentformref.value.validate(async (valid, fields) => {
    if (valid) {
      try {
        const absent = absents.value[handleIndex];
        const data = await absenthttp.handleSubAbsent(
          absent.id,
          absentform.status,
          absentform.response_content
        );
        // console.log(data);
        // splice 删除、data替换
        absents.value.splice(handleIndex, 1, data);
        dialgovisible.value = false;
        ElMessage.success("下属考勤处理成功！");
      } catch (detail) {
        ElMessage.error(detail);
      }
    }
  });
};
</script>

<template>
  <Dialog title="处理考勤" v-model="dialgovisible" @submit="onSubmitabsent">
    <el-form :model="absentform" :rules="rules" ref="absentformref">
      <el-form-item label="结果" prop="title">
        <el-radio-group v-model="absentform.status" class="ml-4">
          <el-radio :value="2">通过</el-radio>
          <el-radio :value="3">拒绝</el-radio>
        </el-radio-group>
      </el-form-item>
      <el-form-item label="理由">
        <el-input
          type="textarea"
          v-model="absentform.response_content"
          autocomplete="off"
        />
      </el-form-item>
    </el-form>
  </Dialog>
  <Main title="下属考勤">
    <el-card>
      <el-table :data="absents" style="width: 100%">
        <el-table-column prop="title" label="标题" width="180" />
        <el-table-column label="发起人">
          <template #default="scope">
            {{'['+ scope.row.requester.department.name + ']' + scope.row.requester.realname}}
          </template>
        </el-table-column>
        <el-table-column prop="absent_type.name" label="类型" width="180" />
        <el-table-column prop="request_content" label="请假原因" />
        <el-table-column label="发起时间">
          <template #default="scope">
            {{ timeFormatter.stringFromDateTime(scope.row.create_time) }}
          </template>
        </el-table-column>
        <el-table-column prop="start_time" label="开始日期" />
        <el-table-column prop="end_time" label="结束日期" />
        <!-- <el-table-column prop="responder.realname" label="审核领导" /> -->
        // 插槽用法
        <el-table-column label="审核领导">
          {{ responder_str }}
        </el-table-column>
        <el-table-column prop="response_content" label="反馈意见" />
        <!-- <el-table-column prop="status" label="审核状态" /> -->
        <el-table-column label="审核状态">
          <template #default="scope">
            <el-tag type="info" v-if="scope.row.status == 1">审核中</el-tag>
            <el-tag type="success" v-else-if="scope.row.status == 2">已通过</el-tag>
            <el-tag type="danger" v-else="(scope.row.status = 3)"
              >已拒绝</el-tag
            >
          </template>
        </el-table-column>
        <el-table-column label="处理">
          <template #default="scope">
            <el-button
              v-if="scope.row.status == 1"
              @click="onShowDialog(scope.$index)"
              type="primary"
              icon="EditPen"
            ></el-button>
            <el-button v-else disabled type="default">已处理</el-button>
          </template>
        </el-table-column>
      </el-table>
      <template #footer>
        <!-- <el-pagination
          size="small"
          layout="prev, pager, next"
          :total="pagination.total"
          :page-size="10"
          v-model:current-page="pagination.page"
        /> -->
        <Pagination
          v-model="pagination.page"
          :total="pagination.total"
        ></Pagination>
      </template>
    </el-card>
  </Main>
</template>

<style scoped></style>
