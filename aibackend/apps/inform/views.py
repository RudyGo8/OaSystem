from rest_framework import viewsets, status
from rest_framework.status import HTTP_200_OK, HTTP_400_BAD_REQUEST
from rest_framework.views import APIView

from .models import Inform, InformRead
from .serializers import InformSerializer, ReadInformSerializer
from django.db.models import Q
from rest_framework.response import Response
from django.db.models import Prefetch


class InformViewSet(viewsets.ModelViewSet):
    queryset = Inform.objects.all()
    serializer_class = InformSerializer

    # 通知列表
    # 1. inform.public = True
    # 2. inform.departments包含了用户所在的部门
    # 3.inform.author = request.user
    def get_queryset(self):
        # 如果多个条件的并查，就需要用到Q函数。需要关注1对多/多对多的关系
        queryset = (self.queryset.select_related('author').prefetch_related(Prefetch('inform_reads', queryset=InformRead.objects.filter(user_id=self.request.user.uid)), "departments").filter(
            Q(public=True) | Q(departments=self.request.user.department) | Q(author=self.request.user)).distinct().order_by('-create_time'))
        return queryset

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        if instance.author.uid == request.user.uid:
            self.perform_destroy(instance)
            return Response(status=status.HTTP_204_NO_CONTENT)
        else:
            return Response(status=status.HTTP_401_UNAUTHORIZED)

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        data = serializer.data
        data['read_count'] = InformRead.objects.filter(inform_id=instance.id).count()
        return Response(data=data)


class ReadInformView(APIView):
    def post(self, request):
        print(f'\n=== ReadInformView POST request ===' )
        print(f'Request data: {request.data}')
        print(f'User: {request.user}, User UID: {request.user.uid}')
        
        serializer = ReadInformSerializer(data=request.data)
        if serializer.is_valid():
            inform_id = serializer.validated_data.get('inform_id')
            print(f'inform_id: {inform_id}')
            
            # Check if already read
            already_read = InformRead.objects.filter(inform_id=inform_id, user_id=request.user.uid).exists()
            print(f'Already read: {already_read}')
            
            if already_read:
                return Response(data={"message": "\u901a\u77e5\u5df2\u8bfb"}, status=HTTP_200_OK)
            else:
                try:
                    inform_read = InformRead.objects.create(inform_id=inform_id, user_id=request.user.uid)
                    print(f'InformRead created: {inform_read.id}')
                    return Response(data={"message": "\u9605\u8bfb\u6210\u529f"}, status=HTTP_200_OK)
                except Exception as e:
                    print(f'Error creating InformRead: {e}')
                    import traceback
                    traceback.print_exc()
                    return Response(data={'detail': f"\u9605\u8bfb\u5931\u8d25\uff01{str(e)}"}, status=HTTP_400_BAD_REQUEST)
        else:
            error_msg = list(serializer.errors.values())[0][0]
            print(f'Serializer error: {error_msg}')
            return Response(data={'detail': error_msg}, status=status.HTTP_400_BAD_REQUEST)
