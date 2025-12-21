<script setup name="Pagination">
import {defineModel, defineProps} from 'vue'

let props = defineProps({
  total: {
    type: Number,
    default: 0
  },
  pageSize: {
    type: Number,
    default: 10
  }
  }
)
let page = defineModel({required: true})

</script>
              
<template>
<el-pagination size="small" layout="prev, pager, next" :total="props.total" :page-size="props.pageSize" v-model:current-page="page"/>
              
</template>
              
<style scoped>
.el-pagination {
  justify-content: center;  
}
            
</style>