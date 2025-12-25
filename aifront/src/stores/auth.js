import { ref, computed } from 'vue'
import { defineStore } from 'pinia'

const USER_KEY = "AI_USER_KEY"
const TOKEN_KEY = "AI_TOKEN_KEY"

export const PermissionChoices = {
  //  All:所有权限;Staff：普通员工权限;Boarder：董事会权限;leader:部门领导权限，
  All: 0b111,
  Staff: 0b000,
  Boarder: 0b001,
  Leader: 0b010,
};

export const useAuthStore = defineStore('auth', () => {
  let _user = ref({})
  let _token = ref("")

  function setUserToken(user, token){
    // 内存
    _user.value = user,
    _token.value = token,
    // 保存到硬盘
    localStorage.setItem(USER_KEY, JSON.stringify(user))
    localStorage.setItem(TOKEN_KEY, token)
  }

  function clearUserToken(){
    _user.value = {},
    _token.value = " ",
    localStorage.removeItem(USER_KEY)
    localStorage.removeItem(TOKEN_KEY)
  }

  // 计算属性
  let user = computed(() => {
    // _user.value = {}
    // 在JS中
    // 1.空对象{}：用if判断，会返回true，Object.keys(_user.value).length==0
    // 2.空字符串“”: 用if判断，会返回false
    if(Object.keys(_user.value) == 0){
      let user_str = localStorage.getItem(USER_KEY)
      if(user_str){
        _user.value = JSON.parse(user_str)
      }

    }
    return _user.value
  })

  let token = computed(() => {
    if(!_token.value){
      let token_str = localStorage.getItem(TOKEN_KEY)
      if(token_str){
        _token.value = token_str
      }
      
    }
    return _token.value
  })

  let is_logined = computed(() => {
    if(Object.keys(user.value).length > 0 && token.value){
      return true;
    }
    return false;
  })

  let own_permissions = computed(()=> {
    //0b000
    let _permission = PermissionChoices.Staff;
    if(is_logined.value){
      if(user.value?.department.name=="董事会"){
        // 0b000 | 0b001 = 0b001
        _permission |= PermissionChoices.Boarder;
      }
      if(user.value?.department.leader.id==user.value.uid){
        // 0b000 | 0b010 = 0b010
        _permission |= PermissionChoices.Leader;
      }
    }
    return _permission;
  });
  
  function has_permission(permissions, opt="|"){
    // opt可选值： | :或运算   & :且运算
    // own_permissions:0b001
    // permissions:[0b000,0b001]
    // 将权限做并集，如果相等，就是拥有权限
    if (!permissions || !Array.isArray(permissions)) {
      return false;
    }
    let results = permissions.map((permission) => (permission & own_permissions.value) == permission);
    if (opt == "|"){
      if (results.indexOf(true) >= 0){
        return true;
      }else{
        return false;
      }
    }else{
      if (results.indexOf(false) >= 0){
        return false;
      }else{
        return true;
      }
    }
  }
    

  return { setUserToken, clearUserToken, user, token, is_logined, has_permission}
})
