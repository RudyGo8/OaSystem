<script setup>
import PageHeader from '@/components/PageHeader.vue';
import {defineProps} from 'vue'

let props = defineProps({
  title :""
})

</script>
              
<template>
 <el-space direction="vertical" fill :size="20" style="width: 100%">
    <PageHeader :content="props.title"></PageHeader>
    <slot></slot>   
 </el-space>          
</template>
              
<style scoped>
.el-space :deep(.el-space__item){
  width: 100%;
}             
</style>