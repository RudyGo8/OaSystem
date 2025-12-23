<script setup name="inform_detail">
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
import { useRoute } from "vue-router";

const route = useRoute();
let inform = reactive({
  title: "",
  content: "",
  create_time: "",
  author: {
    username: "",
    department: {
      name: "",
    },
  },
});

onMounted(async () => {
  try {
    // http://127.0.0.1:8000/inform/inform/1
    const pk = route.params.pk;
    let data = await informHttp.getInformDetail(pk);
    console.log(data);
    Object.assign(inform, data);
  } catch (detail) {
    ElMessage.error(detail);
  }
});
</script>

<template>
  <Main title="通知详情">
    <el-card>
      <template #header>
        <div style="text-align: center">
          <h2 style="padding-bottom: 20px">{{ inform.title }}</h2>
          <div>
            <span style="margin-right: 20px">作者：{{ inform.author.realname }}</span>
            <span>发布时间：{{ timeFormatter.stringFromDateTime(inform.create_time) }}</span>
          </div>
        </div>
      </template>
      <template #default>
            <div v-html="inform.content" class="content"></div>
      </template>
      <template #footer>
        阅读量: 100
      </template>
    </el-card>
  </Main>
</template>

<style scoped>
.content :deep(img) {
  max-width: 100%;
}
</style>
