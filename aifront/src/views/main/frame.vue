<script setup name="frame">
import { ref, computed, reactive } from "vue";
import { Expand, Fold } from "@element-plus/icons-vue";
import { useAuthStore } from "@/stores/auth";
import router from "@/router";
import authHttp from "@/api/authHttp";
import { ElMessage } from "element-plus";

const authStore = useAuthStore();
// console.log("user:", authStore.user);

let isCollapse = ref(false);
let dialogVisible = ref(false);
let formTag = ref();
let formLabelWidth = "90px";
let resetPwdForm = reactive({
  oldpwd: "",
  pwd1: "",
  pwd2: "",
});
let rules = reactive({
  oldpwd: [
    { required: true, message: "请输入旧密码！", trigger: "blur" },
    { min: 6, max: 20, message: "密码长度需在6~20之间！", trigger: "blur" },
  ],
  pwd1: [
    { required: true, message: "请输入新密码！", trigger: "blur" },
    { min: 6, max: 20, message: "密码长度需在6~20之间！", trigger: "blur" },
  ],
  pwd2: [
    { required: true, message: "请确认密码！", trigger: "blur" },
    { min: 6, max: 20, message: "密码长度需在6~20之间！", trigger: "blur" },
  ],
});

let asidewidth = computed(() => {
  if (isCollapse.value) {
    return "60px";
  } else {
    return "250px";
  }
});

const onCollapseaside = () => {
  isCollapse.value = !isCollapse.value;
};

const onExit = () => {
  authStore.clearUserToken();
  router.push({ name: "login" });
};

const onControlResetlPwdDialg = () => {
  (resetPwdForm.oldpwd = ""),
    (resetPwdForm.pwd1 = ""),
    (resetPwdForm.pwd2 = ""),
    (dialogVisible.value = true);
};

const onSubmit = () => {
  formTag.value.validate(async (valid, fields) => {
    if (valid) {
      try {
        await authHttp.resetPwd(
          resetPwdForm.oldpwd,
          resetPwdForm.pwd1,
          resetPwdForm.pwd2
        );
        ElMessage.success("修改密码成功！");
        dialogVisible.value = false;
      } catch (detail) {
        ElMessage.error(detail);
      }
    } else {
      ElMessage.info("请按要求填写字段！");
    }
  });
};
</script>

<template>
  <el-container class="container">
    <el-aside class="aside" :width="asidewidth">
      <router-link to="/" class="brand"
        ><strong>OA</strong><span v-show="!isCollapse">系统</span></router-link
      >
      <el-menu
        :router='true'
        active-text-color="#ffd04b"
        background-color="#545c64"
        class="el-menu-vertical-demo"
        default-active="2"
        text-color="#fff"
        :collapse="isCollapse"
        :collapse-transition="false"
        
      >
        <el-menu-item index="1" :route="{ name: 'home' }">
          <el-icon><HomeFilled /></el-icon>
          <span>首页</span>
        </el-menu-item>
        <el-sub-menu index="2">
          <template #title>
            <el-icon><User /></el-icon>
            <span>考勤管理</span>
          </template>
          <el-menu-item index="2-1" :route="{name:'myabsent'}">
            <el-icon><UserFilled /></el-icon>
            <span >个人考勤</span>
          </el-menu-item>
          <el-menu-item index="2-2" :route="{name:'subabsent'}">
            <el-icon><User /></el-icon>
            <span>下属考勤</span>
          </el-menu-item>
        </el-sub-menu>

        <el-sub-menu index="3">
          <template #title>
            <el-icon><Bell /></el-icon>
            <span>通知管理</span>
          </template>
          <el-menu-item index="3-1" :route="{name:'inform_publish'}">
            <el-icon><Message /></el-icon>
            <span>发布通知</span>
          </el-menu-item>
          <el-menu-item index="3-2" :route="{name:'inform_list'}">
            <el-icon><DocumentCopy /></el-icon>
            <span>通知列表</span>
          </el-menu-item>
        </el-sub-menu>

        <el-sub-menu index="4">
          <template #title>
            <el-icon><Avatar /></el-icon>
            <span>员工管理</span>
          </template>
          <el-menu-item index="4-1" :route="{name:'staff_add'}">
            <el-icon><CirclePlus /></el-icon>
            <span>新增员工</span>
          </el-menu-item>
          <el-menu-item index="4-2" :route="{name:'staff_list'}">
            <el-icon><List /></el-icon>
            <span>员工列表</span>
          </el-menu-item>
        </el-sub-menu>
      </el-menu>
    </el-aside>
    <el-container>
      <el-header class="header">
        <div class="left-header">
          <el-button
            v-show="isCollapse"
            :icon="Expand"
            circle
            @click="onCollapseaside"
          />
          <el-button
            v-show="!isCollapse"
            :icon="Fold"
            circle
            @click="onCollapseaside"
          />
        </div>

        <el-dropdown>
          <span class="el-dropdown-link">
            <!-- [{{ authStore.user.department.name }}]{{ authStore.user.realname }} -->
            <template v-if="authStore.user.department">
              [{{ authStore.user.department.name }}]{{
                authStore.user.realname
              }}
            </template>
            <template v-else>
              {{ authStore.user.realname }}
            </template>
            <el-icon class="el-icon--right">
              <arrow-down />
            </el-icon>
          </span>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item @click="onControlResetlPwdDialg"
                >修改密码</el-dropdown-item
              >
              <el-dropdown-item divided @click="onExit"
                >退出登录</el-dropdown-item
              >
            </el-dropdown-menu>
          </template>
        </el-dropdown>
      </el-header>
      <el-main class="main"><router-view></router-view></el-main>
    </el-container>
  </el-container>
  <el-dialog v-model="dialogVisible" title="修改密码" width="500">
    <el-form :model="resetPwdForm" :rules="rules" ref="formTag">
      <el-form-item label="旧密码" :label-width="formLabelWidth" prop="oldpwd">
        <el-input
          v-model="resetPwdForm.oldpwd"
          autocomplete="off"
          type="password"
        ></el-input>
      </el-form-item>
      <el-form-item label="新密码" :label-width="formLabelWidth" prop="pwd1">
        <el-input
          v-model="resetPwdForm.pwd1"
          autocomplete="off"
          type="password"
        ></el-input>
      </el-form-item>
      <el-form-item label="确认密码" :label-width="formLabelWidth" prop="pwd2">
        <el-input
          v-model="resetPwdForm.pwd2"
          autocomplete="off"
          type="password"
        ></el-input>
      </el-form-item>
    </el-form>
    <template #footer>
      <div class="dialog-footer">
        <el-button @click="dialogVisible = false">Cancel</el-button>
        <el-button type="primary" @click="onSubmit"> Confirm </el-button>
      </div>
    </template>
  </el-dialog>
</template>

<style scoped>
.container {
  height: 100vh;
  background-color: aliceblue;
}
.aside {
  background-color: #343a50;
  box-shadow: 0 14px 28px rgba(0, 0, 0, 0.25), 0 10px 10px rgba(0, 0, 0, 0.22);
}

.aside .brand {
  color: #fff;
  text-decoration: none;
  display: flex;
  justify-content: center;
  align-items: center;
  height: 60px;
  border-bottom: 1px solid black;
  align-items: center;
  font-size: 20px;
}

.header {
  background-color: #fff;
  border-bottom: 1px solid #e6e6e6;
  height: 60px;
  display: flex;
  justify-content: space-between;
}
.header .left-header {
  display: flex;
  align-items: center;
}
.el-dropdown-link {
  display: flex;
  align-items: center;
}
</style>
