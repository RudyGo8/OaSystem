<script setup name="home">
import Main from "@/components/Main.vue";
import Dialog from "@/components/Dialog.vue";
import Pagination from "@/components/Pagination.vue";
import { ref, reactive, onMounted } from "vue";
import timeFormatter from "@/utils/timeFormatter";
import staffHttp from "@/api/staffHttp";
import { useAuthStore } from "@/stores/auth";
import { ElMessage } from "element-plus";
import informHttp from "@/api/informHttp";
import homeHttp from "@/api/homeHttp";

import * as echarts from "echarts";

let informs = ref([]);
let absents = ref([]);

onMounted(async () => {
  try {
    informs.value = await homeHttp.getLatestInforms();
    absents.value = await homeHttp.getLatestAbsent();
    console.log("请假：", absents.value);
    console.log(informs.value);
    let rows = await homeHttp.getDepartmentStaffCount();
    // console.log("mounted");
    // console.log(rows);
    // 基于准备好的dom，初始化echarts实例
    var myChart = echarts.init(document.getElementById("department-staff-count"));
    // 绘制图表
    let xdatas = [];
    let ydatas = [];
    for (let row of rows) {
      xdatas.push(row.name);
      ydatas.push(row.staff_count);
    }

    myChart.setOption({
      tooltip: {},
      xAxis: {
        data: xdatas,
      },
      yAxis: {},
      series: [
        {
          name: "员工数量",
          type: "bar",
          data: ydatas,
        },
      ],
    });
  } catch (detail) {
    ElMessage.error(detail);
  }
});
</script>

<template>
  <Main title="首页">
    <el-card>
      <template #header>
        <h2>部门员工数量</h2>
      </template>
      <div id="department-staff-count" style="width: 100%; height: 300px"></div>
    </el-card>

    <el-row :gutter="20">
      <el-col :span="12">
        <el-card>
          <template #header>
            <h2>最新通知</h2>
          </template>
          <el-table :data="informs">
            <el-table-column label="标题">
              <template #default="scope">
                <router-link
                  :to="{
                    name: 'inform_detail',
                    params: { pk: scope.row.id },
                  }"
                >
                  {{ scope.row.title }}
                </router-link>
              </template>
            </el-table-column>

            <el-table-column label="发布者" prop="author.realname"></el-table-column>

            <el-table-column label="发布时间">
              <template #default="scope">
                {{ timeFormatter.stringFromDate(scope.row.create_time) }}
              </template>
            </el-table-column>

            <el-table-column label="是否已读">
              <template #default="scope">
                <el-tag v-if="scope.row.inform_reads.length > 0">已读</el-tag>
                <el-tag v-else type="danger">未读</el-tag>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>

      <el-col :span="12">
        <el-card>
          <template #header>
            <h2>最新请假</h2>
          </template>
          <el-table :data="absents">
            <el-table-column label="部门" prop="requester.department.name"></el-table-column>
            <el-table-column label="发起人" prop="requester.realname"></el-table-column>
            <el-table-column label="起始日期" prop="start_time"></el-table-column>
            <el-table-column label="结束日期" prop="end_time"></el-table-column>
            <el-table-column label="发起时间">
              <template #default="scope">
                {{ timeFormatter.stringFromDate(scope.row.create_time) }}
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>
  </Main>
</template>

<style scoped></style>
