from django.db import models
from django.contrib.auth.models import PermissionsMixin, BaseUserManager, AbstractBaseUser
from django.contrib.auth.hashers import make_password
from shortuuid.django_fields import ShortUUIDField


# Create your models here.

class UserStatusChoices(models.IntegerChoices):
    # 已经激活的
    ACTIVED = 1
    # 没有激活
    UNACTIVE = 2
    # 被锁定
    LOCKED = 3


class AIUserManager(BaseUserManager):
    use_in_migrations = True

    def _create_user(self, realname, email, password, **extra_fields):
        """
        Create and save a user with the given username, email, and password.
        """
        if not realname:
            raise ValueError("The given username must be set")
        email = self.normalize_email(email)
        user = self.model(realname=realname, email=email, **extra_fields)
        user.password = make_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, realname, email=None, password=None, **extra_fields):
        # 创建普通
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        return self._create_user(realname, email, password, **extra_fields)

    def create_superuser(self, realname, email=None, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        # 创建超级用户时为激活状态
        extra_fields.setdefault("status", UserStatusChoices.ACTIVED)

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")
        return self._create_user(realname, email, password, **extra_fields)


# 重写User模型
class AIUser(AbstractBaseUser, PermissionsMixin):
    """
    自定义User模型
    """
    # 设置UUID为主键，但是其他表引用ID时会报错，因此需要将关联的表全部删掉重新迁移
    uid = ShortUUIDField(primary_key=True)
    realname = models.CharField(max_length=150, unique=False)
    email = models.EmailField(unique=True, blank=False)
    is_staff = models.BooleanField(default=True)
    status = models.IntegerField(choices=UserStatusChoices.choices, default=UserStatusChoices.UNACTIVE)
    is_active = models.BooleanField(default=True)
    date_joined = models.DateTimeField(auto_now=True)
    department = models.ForeignKey(
        "AIDepartment", null=True, on_delete=models.SET_NULL, related_name="staffs", related_query_name="staffs")

    objects = AIUserManager()

    EMAIL_FIELD = "email"
    # 鉴权
    # from django.contrib.auth import authenticate
    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["realname", "password"]

    def clean(self):
        super().clean()
        self.email = self.__class__.objects.normalize_email(self.email)

    def get_full_name(self):
        return self.realname

    def get_short_name(self):
        """Return the short name for the user."""
        return self.realname

    class Meta:
        ordering = ("-date_joined",)


class AIDepartment(models.Model):
    '''部门表'''
    name = models.CharField(max_length=50)
    intro = models.CharField(max_length=200)
    leader = models.OneToOneField(AIUser, null=True, on_delete=models.SET_NULL, related_name="leader_department")
    manager = models.ForeignKey(AIUser, null=True, on_delete=models.SET_NULL, related_name="manager_department")
