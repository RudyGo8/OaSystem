'''
@create_time: 2025/12/7 下午6:39
@Author: GeChao
@File: utils.py
'''

def get_response(request):
    # 获取审批者
    '''
    如果是部门leader
        如果是董事会，则无审批人
        不是董事会，部门管理者
    如果不是部门leader 则由leader审批
    如果是董事会的leader，则直接通过
    '''
    user = request.user
    if user.department.leader.uid == user.uid:
        if user.department.name == '董事会':
            responder = None
        else:
            responder = user.department.manager
    else:
        responder = user.department.leader

    return responder