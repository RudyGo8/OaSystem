import frame from "@/views/main/frame.vue";
import myabsent from "@/views/absent/my.vue";
import subabsent from "@/views/absent/sub.vue";
import inform_detail from "@/views/inform/detail.vue";
import publish from "@/views/inform/publish.vue";
import inform_list from "@/views/inform/list.vue";
import staff_add from "@/views/staff/add.vue";
import staff_list from "@/views/staff/list.vue";
import home from "@/views/home/home.vue";
import absent from "@/views/absent/index.vue";
import inform from "@/views/inform/index.vue";
import staff from "@/views/staff/index.vue";
import llm_chat from "@/views/llm/index.vue";
import llm_knowledge from "@/views/llm/knowledge.vue";
import mcp from "@/views/mcp/index.vue";
import mcp_server from "@/views/mcp/server.vue";
import worklog from "@/views/worklog/index.vue";
import mylog from "@/views/worklog/mylog.vue";
import schedule from "@/views/schedule/index.vue";
import schedule_list from "@/views/schedule/list.vue";
import { PermissionChoices } from "@/stores/auth";

const routes = [
  {
    path: "/",
    name: "frame",
    component: frame,
    children: [
      {
        path: "/",
        name: "home",
        component: home,
        meta: {
          icon: "HomeFilled",
          text: "首页",
          permissions: [PermissionChoices.Staff],
          opt: "|",
        },
      },
      {
        path: "/absent",
        name: "absent",
        component: absent,
        meta: {
          icon: "User",
          text: "考勤管理",
          permissions: [PermissionChoices.Staff],
          opt: "|",
        },
        children: [
          {
            path: "my",
            name: "myabsent",
            component: myabsent,
            meta: {
              icon: "UserFilled",
              text: "个人考勤",
              permissions: [PermissionChoices.Staff],
              opt: "|",
            },
          },
          {
            path: "sub",
            name: "subabsent",
            component: subabsent,
            meta: {
              icon: "User",
              text: "下属考勤",
              permissions: [PermissionChoices.Boarder, PermissionChoices.Leader],
              opt: "|",
            },
          },
        ],
      },
      {
        path: "/inform",
        name: "inform",
        component: inform,
        meta: {
          icon: "Bell",
          text: "通知管理",
          permissions: [PermissionChoices.Staff],
          opt: "|",
        },
        children: [
          {
            path: "publist",
            name: "inform_publish",
            component: publish,
            meta: {
              icon: "Message",
              text: "发布通知",
              permissions: [PermissionChoices.Boarder, PermissionChoices.Leader],
              opt: "|",
            },
          },
          {
            path: "detail/:pk",
            name: "inform_detail",
            component: inform_detail,
            meta: {
              hidden: true,
            },
          },
          {
            path: "list",
            name: "inform_list",
            component: inform_list,
            meta: {
              icon: "DocumentCopy",
              text: "通知列表",
              permissions: [PermissionChoices.Staff],
              opt: "|",
            },
          },
        ],
      },

      {
        path: "/staff",
        name: "staff",
        component: staff,
        meta: {
          icon: "Avatar",
          text: "员工管理",
          permissions: [PermissionChoices.Boarder, PermissionChoices.Leader],
          opt: "|",
        },
        children: [
          {
            path: "add",
            name: "staff_add",
            component: staff_add,
            meta: {
              icon: "CirclePlus",
              text: "新增员工",
              permissions: [PermissionChoices.Boarder, PermissionChoices.Leader],
              opt: "|",
            },
          },
          {
            path: "list",
            name: "staff_list",
            component: staff_list,
            meta: {
              icon: "List",
              text: "员工列表",
              permissions: [PermissionChoices.Boarder, PermissionChoices.Leader],
              opt: "|",
            },
          },
        ],
      },
      {
        path: "/worklog",
        name: "worklog",
        component: worklog,
        meta: {
          icon: "Notebook",
          text: "工作日志",
          permissions: [PermissionChoices.Staff],
          opt: "|",
        },
        children: [
          {
            path: "mylog",
            name: "mylog",
            component: mylog,
            meta: {
              icon: "EditPen",
              text: "我的日志",
              permissions: [PermissionChoices.Staff],
              opt: "|",
            },
          },
        ],
      },
      {
        path: "/schedule",
        name: "schedule",
        component: schedule,
        meta: {
          icon: "Calendar",
          text: "日程管理",
          permissions: [PermissionChoices.Staff],
          opt: "|",
        },
        children: [
          {
            path: "list",
            name: "schedule_list",
            component: schedule_list,
            meta: {
              icon: "Tickets",
              text: "我的日程",
              permissions: [PermissionChoices.Staff],
              opt: "|",
            },
          },
        ],
      },
      {
        path: "/llm_chat",
        name: "llm_chat",
        component: llm_chat,
        meta: {
          icon: "Service",
          text: "LLM助手",
          permissions: [PermissionChoices.Staff],
          opt: "|",
        },
      },
      {
        path: "/llm_knowledge",
        name: "llm_knowledge",
        component: llm_knowledge,
        meta: {
          icon: "FolderAdd",
          text: "知识库",
          permissions: [PermissionChoices.Staff],
        },
      },
      {
        path: "/mcp",
        name: "mcp",
        component: mcp,
        meta: {
          icon: "Connection",
          text: "MCP服务",
          permissions: [PermissionChoices.Staff],
          opt: "|",
        },
        children: [
          {
            path: "servers",
            name: "mcp_servers",
            component: mcp_server,
            meta: {
              icon: "Connection",
              text: "服务管理",
              permissions: [PermissionChoices.Staff],
              opt: "|",
            },
          },
        ],
      },
    ],
  },
];

export default routes;
