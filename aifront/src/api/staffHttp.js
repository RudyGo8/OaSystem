import http from "./http";

const getAllDeaprtment = () => {
  const path = "/staff/departments"
  return http.get(path)
}

export default {
  getAllDeaprtment
}