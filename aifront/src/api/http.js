import axios from 'axios'
import { useAuthStore} from '@/stores/auth'

class Http {
  constructor() {
    this.instance = axios.create({
      baseURL: import.meta.env.VITE_BASE_URL,
      timeout: 5000
    
    });
    
    this.instance.interceptors.request.use((config) => {
      // console.log('request')
      const authStore = useAuthStore();
      const token = authStore.token;
      // console.log(token);
      
      if(token){
        config.headers.Authorization = "JWT " + token;
        // console.log(config.headers.Authorization);
      }
      return config;
    })
    
  }

  post(path, data){
    // console.log('instance是否存在：', this.instance) // 核心：看是否为 undefined
    return new Promise(async (resolve, reject) => {
      try{
        
        let result = await this.instance.post(path, data)
        resolve(result.data);

      }catch(err){
        console.log(err)
        
        if(err.response && err.response.data){
          // 尝试获取详细错误信息
          let detail = err.response.data.detail || JSON.stringify(err.response.data);
          reject(detail);
        }else{
          reject(err.message);
        }
      }
      
    })
  }

  get(path, params){ 
    return new Promise(async (resolve, reject) => {
      try {
        let result = await this.instance.get(path, {params})
        resolve(result.data)
      }catch(err){
        let detail = err.response.data.detail;
          reject(detail);
      }
    })
  }
  delete(path){ 
    return new Promise(async (resolve, reject) => {
      try {
        let result = await this.instance.delete(path)
        // 因为服务端的delete方法，只是返回一个状态码，并没有数据，所以直接把result返回回去
        resolve(result)
      }catch(err){
        let detail = err.response.data.detail;
          reject(detail);
      }
    })
  }

  downloadFile(path, params) {
    return new Promise(async (resolve, reject) => {
      try {
        let result = await this.instance.get(path, {
          params,
          responseType: "blob",
        });
        resolve(result.data);
      } catch (err) {
        let detail = err.response.data.detail;
        reject(detail);
      }
    });
  }


  put(path, data){
    return new Promise(async (resolve, reject) => {
      try{
        
        let result = await this.instance.put(path, data)
        resolve(result.data);

      }catch(err){
      
          let detail = err.response.data.detail;
          reject(detail);
        }
        
      }
    )
  }
    
  
}


export default new Http()