<script setup name="staff_add">
import Main from "@/components/Main.vue";
import { ref, reactive, onMounted, computed, watch } from "vue";
import staffHttp from "@/api/staffHttp";
import { ElMessage } from "element-plus";
import { useAuthStore } from "@/stores/auth";
import { useRouter } from "vue-router";

const route = useRouter();

const authStore = useAuthStore();
// 只有部门的leader可以给本部门新增员工
let staffForm = reactive({
  email: "",
  realname: "",
  password: "",
});

const formRef = ref();

let rules = reactive({
  email: [{ required: true, message: "请输入邮箱！", trigger: "blur" }],
  realname: [{ required: true, message: "请输入姓名", trigger: "blur" }],
  password: [{ required: true, message: "请输入密码！", trigger: "blur" }],
});

const onSubmit = () => {
  formRef.value.validate(async (valid, fields) => {
    if (valid) {
      try {
        console.log(staffForm);
        await staffHttp.addStaff(staffForm.email, staffForm.realname, staffForm.password);
        ElMessage.success("员工添加成功");
        route.push({name: "staff_list"});
      } catch (detail) {
        ElMessage.error(detail);
      }
    }
  });
};
</script>

<template>
  <Main title="新增员工">
    <el-card shadow="alawys">
      <el-form :rules="rules" :model="staffForm" ref="formRef" label-width="80px">
        <el-form-item label="姓名" prop="realname">
          <el-input v-model="staffForm.realname" placeholder="请输入姓名"></el-input>
        </el-form-item>

        <el-form-item label="邮箱" prop="email">
          <el-input v-model="staffForm.email" placeholder="请输入邮箱"></el-input>
        </el-form-item>

        <el-form-item label="密码" prop="password">
          <el-input v-model="staffForm.password" placeholder="请输入密码"></el-input>
        </el-form-item>

        <el-form-item label="部门">
          <el-input readonly disabled placeholder="请输入部门" :value="authStore.user.department.name"></el-input>
        </el-form-item>

        <el-form-item label="领导">
          <el-input readonly disabled :placeholder="'【' + authStore.user.email + '】' + authStore.user.realname"></el-input>
        </el-form-item>

        <el-form-item>
          <div style="text-align: right; flex: 1">
            <el-button type="primary" @click="onSubmit">提交</el-button>
          </div>
        </el-form-item>
      </el-form>
    </el-card>
  </Main>
</template>

<style scoped></style>
