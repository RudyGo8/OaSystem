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
        },
      },
      {
        path: "absent",
        name: "absent",
        component: absent,
        meta: {
          icon: "User",
          text: "考勤管理",
        },
        children: [
          {
            path: "/my",
            name: "myabsent",
            component: myabsent,
            meta: {
              icon: "UserFilled",
              text: "个人考勤",
            },
          },
          {
            path: "/sub",
            name: "subabsent",
            component: subabsent,
            meta: {
              icon: "User",
              text: "下属考勤",
            },
          },
        ],
      },
      {
        path: "inform",
        name: "inform",
        component: inform,
        meta: {
          icon: "Bell",
          text: "通知管理",
        },
        children: [
          {
            path: "/publist",
            name: "inform_publish",
            component: publish,
            meta: {
              icon: "Message",
              text: "发布通知",
            },
          },
          { path: "/detail/:pk", name: "inform_detail", component: inform_detail },
          {
            path: "/list",
            name: "inform_list",
            component: inform_list,
            meta: {
              icon: "DocumentCopy",
              text: "通知列表",
            },
          },
        ],
      },

      {
        path: "staff",
        name: "staff",
        component: staff,
        meta: {
          icon: "Avatar",
          text: "员工管理",
        },
        children: [
          {
            path: "/add",
            name: "staff_add",
            component: staff_add,
            meta: {
              icon: "CirclePlus",
              text: "新增员工",
            },
          },
          {
            path: "/list",
            name: "staff_list",
            component: staff_list,
            meta: {
              icon: "List",
              text: "员工列表",
            },
          },
        ],
      },
    ],
  },
];

export default routes;