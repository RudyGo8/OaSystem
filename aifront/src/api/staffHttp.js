import http from "./http";

const getAllDeaprtment = () => {
  const path = "/staff/departments"
  return http.get(path)
}

const addStaff = (email,realname, password)=> {
  const path = "/staff/staff"
  return http.post(path, {email,realname, password})
}

const getStaffList = (page=1, size=10) => {
  // 模板字符串
  const path = `/staff/staff?page=${page}&size=${size}`;
  return http.get(path);
}
export default {
  getAllDeaprtment,
  addStaff,
  getStaffList
}