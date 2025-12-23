from django.db import models

from apps import ai_auth


class Inform(models.Model):
    title = models.CharField(max_length=100)
    content = models.TextField()
    create_time = models.DateTimeField(auto_now_add=True)
    # 如果前端上传的department_ids为0，则表示是公开,所有部门可见
    public = models.BooleanField(default=False)
    author = models.ForeignKey('ai_auth.AIUser', on_delete=models.CASCADE, related_name='informs', related_query_name='informs')
    # departments: 序列化的时候，前端上传部门id，我们通过department_ids来获取部门对象
    departments = models.ManyToManyField('ai_auth.AIDepartment', related_name='informs', related_query_name='informs')

    class Meta:
        ordering = ['-create_time']


class InformRead(models.Model):
    inform = models.ForeignKey(Inform, on_delete=models.CASCADE, related_name='inform_reads', related_query_name='inform_reads')
    user = models.ForeignKey('ai_auth.AIUser', on_delete=models.CASCADE, related_name='reads', related_query_name='reads')
    read_time = models.DateTimeField(auto_now_add=True)

    class Meta:
        # inform和user组合的数据，必须唯一
        unique_together = ['inform', 'user']
