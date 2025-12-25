import http from "./http";

const getAllDeaprtment = () => {
  const path = "/staff/departments"
  return http.get(path)
}

const addStaff = (email,realname, password)=> {
  const path = "/staff/staff"
  return http.post(path, {email,realname, password})
}

// const getStaffList = (page=1, size=10) => {
//   // 模板字符串
//   const path = `/staff/staff?page=${page}&size=${size}`;
//   return http.get(path);
// }
const getStaffList = (page = 1, size = 10, params) => {
  const path = `/staff/staff`;
  params = params ? params : {};
  params["page"] = page;
  params["size"] = size;
  return http.get(path, params);
};


const updateStaffStatus = (staff_id, status) => {
  const path = "/staff/staff/" + staff_id;
  return http.put(path, { status });
};

const downloadStaffs = (pks) => {
  const path = "staff/download";
  return http.downloadFile(path, { pks: JSON.stringify(pks) });
};



export default {
  getAllDeaprtment,
  addStaff,
  getStaffList,
  updateStaffStatus,
  downloadStaffs,
}