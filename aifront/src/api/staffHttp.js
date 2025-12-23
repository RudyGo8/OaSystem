import http from "./http";

const getAllDeaprtment = () => {
  const path = "/staff/departments"
  return http.get(path)
}

const addStaff = (email,username, password)=> {
  const path = "/staff/add"
  return http.post(path, {email,username, password})
}
export default {
  getAllDeaprtment,
  addStaff
}