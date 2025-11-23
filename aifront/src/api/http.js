import axios from 'axios'
import { useAuthStore} from '@/stores/auth'

class Http {
  constructor() {
    this.instance = axios.create({
      baseURL: import.meta.env.VITE_BASE_URL,
      timeout: 5000
    
    });
    
    this.instance.interceptors.request.use((config) => {
      console.log('request')
      const authStore = useAuthStore();
      const token = authStore.token;
      // console.log(token);
      
      if(token){
        config.headers.Authorization = "JWT " + token;
        // console.log(config.headers.Authorization);
      return config
    }
  }
    )
    
  }

  post(path, data){
    return new Promise(async (resolve, reject) => {
      try{
        let result = await this.instance.post(path, data)
        resolve(result.data);

      }catch(err){
        let detail = err.response.data.detail;
        reject(detail)
      }
      
    })
  }

  get(path, params){ 
    return this.instance.get(path, {params})
  }

}



export default new Http()