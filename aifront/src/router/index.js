import { createRouter, createWebHashHistory } from 'vue-router'
import login from '@/views/login/login.vue'
import frame from '@/views/main/frame.vue'
import myabsent from '@/views/absent/my.vue'
import subabsent from '@/views/absent/sub.vue'
import inform_detail from '@/views/inform/detail.vue'
import publish from '@/views/inform/publish.vue'
import inform_list from '@/views/inform/list.vue'
import { useAuthStore} from '@/stores/auth'
import staff_add from '@/views/staff/add.vue'
import staff_list from '@/views/staff/list.vue'
import home from '@/views/home/home.vue'

const router = createRouter({
  history: createWebHashHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'frame',
      component: frame,
      children: [
        {path: '/', name: 'home', component: home},
        {path: 'absent/my', name: 'myabsent', component: myabsent},
        {path: 'absent/sub', name: 'subabsent', component: subabsent},
        {path: 'inform/publist', name: 'inform_publish', component: publish},
        {path: 'inform/detail/:pk', name: 'inform_detail', component: inform_detail},
        {path: 'inform/list', name: 'inform_list', component: inform_list},
        {path: 'staff/add', name: 'staff_add', component: staff_add},
        {path: 'staff/list', name: 'staff_list', component: staff_list},
        

      ],
    },
  {
    
      path: '/login',
      name: 'login',
      component: login
      
    },
  ],
})

router.beforeEach((to, from) => {
  // 全局守卫判断登录
  const authStore = useAuthStore()
  if(!authStore.is_logined && to.name != 'login'){
    return {name: 'login'}
  }

})

export default router
