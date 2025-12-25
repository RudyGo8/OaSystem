<script setup name="myabsent">
import PageHeader from "@/components/PageHeader.vue";
import absenthttp from "@/api/absenthttp.js";
import { reactive, ref, onMounted, computed, watch } from "vue";
import { ElMessage } from "element-plus";
import timeFormatter from "@/utils/timeFormatter.js";
import Main from '@/components/Main.vue'
import Pagination from '@/components/Pagination.vue'
import Dialog from '@/components/Dialog.vue'

const formLabelWidth = 100;
const dialogFormVisible = ref(false);
const absenformref = ref();

// 个人考勤
const absents = ref([]);

const rules = ref({
  title: [{ required: true, message: "请输入标题！", trigger: "blur" }],
  absent_type_id: [
    { required: true, message: "请输入请假类型！", trigger: "change" },
  ],
  date_range: [
    { required: true, message: "请输入请假时间！", trigger: "blur" },
  ],
  request_content: [
    { required: true, message: "请输入请假理由！", trigger: "blur" },
  ],
});
const absentform = reactive({
  title: "",
  absent_type_id: null,
  date_range: [],
  request_content: "",
});
let absent_types = ref([]);
let responder = reactive({
  email: "",
  realname: "",
});
let pagination = reactive({
  total: 0,
  page: 1
});

let responder_str = computed(() => {
  if (responder.email) {
    return "[" + responder.email + "]" + responder.realname;
  } else {
    return "无";
  }
});


const onShowDialog = () => {
  (absentform.title = ""),
    (absentform.absent_type_id = null),
    (absentform.date_range = []),
    (absentform.request_content = ""),
    (dialogFormVisible.value = true);
};

const requestAbsents =async (page)=>{
  try{
    let absents_data = await absenthttp.getMyAbsents(page);
    let total = absents_data.count;
    pagination.total = total
    let results = absents_data.results;
    absents.value = results;
  } catch (detail) {
    ElMessage.error(detail);
  }
}

watch(() => pagination.page, (value) => {
  requestAbsents(value);
})
const onSubmitabsent = () => {
  absenformref.value.validate(async (valid, fields) => {
    if (valid) {
      let data = {
        title: absentform.title,
        absent_type_id: absentform.absent_type_id,
        start_time: absentform.date_range[0],
        end_time: absentform.date_range[1],
        request_content: absentform.request_content,
      };
      // console.log(data);
      try {
        let absent = await absenthttp.applyabsent(data);
        // console.log(absents);
        absents.value.unshift(absent)
        ElMessage.success('成功！')
        dialogFormVisible.value = false;
      } catch (detail) {
        ElMessage.error(detail);
      }
    }
  });
};

onMounted(async () => {
  try {
    //1.获取请假类型
    let absent_types_data = await absenthttp.getAbsentTypes();
    absent_types.value = absent_types_data;

    //2.获取审批者
    let responder_data = await absenthttp.getResponder();
    responder.value = responder_data;
    Object.assign(responder, responder_data);

    //3.获取个人考勤列表(后端在settings里设置了分页，返回类型发生改变)
    requestAbsents(1)
  } catch (detail) {
    ElMessage.error(detail);
  }
});
</script>

<template>
  <Main title="个人考勤">
    <el-card style="text-align: right">
      <el-button type="primary " @click="onShowDialog"
        ><el-icon><Plus /></el-icon>发起考勤</el-button>
    </el-card>
    <el-card>
      <el-table :data="absents" style="width: 100%">
        <el-table-column prop="title" label="标题" width="180" />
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
            <el-tag type="danger" v-else="(scope.row.status = 3)">已拒绝</el-tag>
          </template>
        </el-table-column>
      </el-table>
      <template #footer>
        <!-- <el-pagination size="small" layout="prev, pager, next" :total="pagination.total" :page-size="10" v-model:current-page="pagination.page"/> -->
        <Pagination v-model="pagination.page" :total="pagination.total"></Pagination>
      </template>
    </el-card>
  </Main>
  <Dialog title="发起请假" v-model="dialogFormVisible" @submit="onSubmitabsent">
    <el-form :model="absentform" :rules="rules" ref="absenformref">
      <el-form-item label="标题" :label-width="formLabelWidth" prop="title">
        <el-input v-model="absentform.title" autocomplete="off" />
      </el-form-item>
      <el-form-item
        label="请假类型"
        :label-width="formLabelWidth"
        prop="absent_type_id"
      >
        <el-select
          v-model="absentform.absent_type_id"
          placeholder="请选择一个类型"
        >
          <el-option
            v-for="item in absent_types"
            :label="item.name"
            :value="item.id"
            :key="item.name"
          />
        </el-select>
      </el-form-item>
      <el-form-item
        label="请假时间"
        :label-width="formLabelWidth"
        prop="date_range"
      >
        <el-date-picker
          v-model="absentform.date_range"
          type="daterange"
          range-separator="到"
          start-placeholder="起始日期"
          end-placeholder="结束日期"
          format="YYYY-MM-DD"
          value-format="YYYY-MM-DD"
        />
      </el-form-item>
      <el-form-item label="邮箱" :label-width="formLabelWidth">
        <el-input :value="responder_str" readonly disabled autocomplete="on" />
      </el-form-item>
      <el-form-item
        label="申请理由"
        :label-width="formLabelWidth"
        prop="request_content"
      >
        <el-input
          type="textarea"
          v-model="absentform.request_content"
          autocomplete="off"
        />
      </el-form-item>
    </el-form>
    <template #footer>
      <div class="dialog-footer">
        <el-button @click="dialogFormVisible = false">取消</el-button>
        <el-button type="primary" @click="onSubmitabsent"> 提交 </el-button>
      </div>
    </template>
  </Dialog>


 
  
</template>

<style scoped>

</style>
