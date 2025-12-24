import http from "./http";

const getAllDeaprtment = () => {
  const path = "/staff/departments"
  return http.get(path)
}

const addStaff = (email,realname, password)=> {
  const path = "/staff/staff"
  return http.post(path, {email,realname, password})
}
export default {
  getAllDeaprtment,
  addStaff
}