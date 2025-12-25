<script setup name="frame">
import { ref, computed, reactive, onMounted } from "vue";
import { Expand, Fold } from "@element-plus/icons-vue";
import { useAuthStore } from "@/stores/auth";
import router from "@/router";
import authHttp from "@/api/authHttp";
import { ElMessage } from "element-plus";
import routes from "@/router/frame";
import { PermissionChoices } from "@/stores/auth";

const authStore = useAuthStore();
// console.log("user:", authStore.user);

let defaultActive = ref("home");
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
  (resetPwdForm.oldpwd = ""), (resetPwdForm.pwd1 = ""), (resetPwdForm.pwd2 = ""), (dialogVisible.value = true);
};

const onSubmit = () => {
  formTag.value.validate(async (valid, fields) => {
    if (valid) {
      try {
        await authHttp.resetPwd(resetPwdForm.oldpwd, resetPwdForm.pwd1, resetPwdForm.pwd2);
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

onMounted(() => {
  defaultActive.value = router.currentRoute.value.name;
});
</script>

<template>
  <el-container class="container">
    <el-aside class="aside" :width="asidewidth">
      <router-link to="/" class="brand"><strong>智能OA</strong><span v-show="!isCollapse">助手</span></router-link>
      <el-menu :router="true" active-text-color="#ffd04b" background-color="#545c64" class="el-menu-vertical-demo" :default-active="defaultActive" text-color="#fff" :collapse="isCollapse" :collapse-transition="false">
        <template v-for="route in routes[0].children">
          <template v-if="authStore.has_permission(route.meta.permissions, route.meta.opt)">
            <el-menu-item v-if="!route.children" :index="route.name" :route="{ name: route.name }">
              <el-icon>
                <component :is="route.meta.icon" />
              </el-icon>
              <span>{{ route.meta.text }}</span>
            </el-menu-item>
            <el-sub-menu v-else index="route.name">
              <template #title>
                <el-icon> <component :is="route.meta.icon" /></el-icon>
                <span>{{ route.meta.text }}</span>
              </template>
              <template v-for="child in route.children">
                <template v-if="authStore.has_permission(child.meta.permissions, child.meta.opt)">
                  <el-menu-item v-if="!child.meta.hidden" :index="child.name" :route="{ name: child.name }">
                    <el-icon> <component :is="child.meta.icon" /></el-icon>
                    <span>{{ child.meta.text }}</span>
                  </el-menu-item>
                </template>
              </template>
            </el-sub-menu>
          </template>
        </template>
      </el-menu>
    </el-aside>
    <el-container>
      <el-header class="header">
        <div class="left-header">
          <el-button v-show="isCollapse" :icon="Expand" circle @click="onCollapseaside" />
          <el-button v-show="!isCollapse" :icon="Fold" circle @click="onCollapseaside" />
        </div>

        <el-dropdown>
          <span class="el-dropdown-link">
            <!-- [{{ authStore.user.department.name }}]{{ authStore.user.realname }} -->
            <template v-if="authStore.user.department"> [{{ authStore.user.department.name }}]{{ authStore.user.realname }} </template>
            <template v-else>
              {{ authStore.user.realname }}
            </template>
            <el-icon class="el-icon--right">
              <arrow-down />
            </el-icon>
          </span>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item @click="onControlResetlPwdDialg">修改密码</el-dropdown-item>
              <el-dropdown-item divided @click="onExit">退出登录</el-dropdown-item>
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
        <el-input v-model="resetPwdForm.oldpwd" autocomplete="off" type="password"></el-input>
      </el-form-item>
      <el-form-item label="新密码" :label-width="formLabelWidth" prop="pwd1">
        <el-input v-model="resetPwdForm.pwd1" autocomplete="off" type="password"></el-input>
      </el-form-item>
      <el-form-item label="确认密码" :label-width="formLabelWidth" prop="pwd2">
        <el-input v-model="resetPwdForm.pwd2" autocomplete="off" type="password"></el-input>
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
