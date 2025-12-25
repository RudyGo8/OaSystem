import http from "./http";

const getLatestInforms = () =>{
  const path = '/home/latest/inform'
  return http.get(path)
}
const getDepartmentStaffCount = () => {
  const path = "/home/department/staff/count";
  return http.get(path);
};

const getLatestAbsent = () => {
  const path = "/home/latest/absent";
  return http.get(path);
};



export default {
  getLatestInforms,
  getDepartmentStaffCount,
  getLatestAbsent,
}
  