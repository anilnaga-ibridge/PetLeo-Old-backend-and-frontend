from django.urls import path

from ServiceProvider.newLogin.views import RegisterAPIView, UpdateMainUserAPIView, FetchMainUserByID, FetchAllUsersAPIView
from ServiceProvider.newLogin.loginViews import LoginAPIView
from ServiceProvider.verify_otp.views import VerifyServiceProviderAPIView
from ServiceProvider.sendEmail.views import SendVerifyEmailServiceProviderAPIView
from ServiceProvider.businessOverview.views import BusinessOverviewAPIView
from ServiceProvider.businessDetails.views import BusinessDetailsAPIView

from ServiceProvider.documentsVerification.views import DocumentVerificationAPIView
from ServiceProvider.forgot_password.views import ForgotPasswordAPIView
from ServiceProvider.reset_password.views import ResetPasswordAPIView
from ServiceProvider.resend_otp.views import ResendOtpAPIView
from ServiceProvider.setUserAccountPassword.views import SetPasswordView

from ServiceProvider.fetchAllUsers.views import FilterAllUsersAPIView
from ServiceProvider.fetchAllPlans.views import FetchAllPlansByUserRoleWithDetailsAPIView
from ServiceProvider.fetchAllPlans.views import PlanPurchaseAPIView, FindUserPlan
from ServiceProvider.logout.views import LogoutView, UserLogoutAPI
from ServiceProvider.calendar.views import FetchAllServiceBookingsDataByUserId

"""
(/api/auth/ServiceProvider/......)
"""

urlpatterns = [
    path('register/', RegisterAPIView.as_view(), name='new-register'),
    path('login/', LoginAPIView.as_view(), name='new-Login'),
    path('verifyOTP/', VerifyServiceProviderAPIView.as_view(), name='verify-otp'),
    path('resendOTP/', ResendOtpAPIView.as_view(), name="resend-otp"),
    
    path('plans/fetchAllByUserRole/', FetchAllPlansByUserRoleWithDetailsAPIView.as_view(), name='fetch-plans-user-role'),
    path('purchase/Plan/', PlanPurchaseAPIView.as_view(), name="purchase-plan"),
    path('find/UserPlan/', FindUserPlan.as_view(), name="find-user-plan"),
    
    path('verifyEmail/', SendVerifyEmailServiceProviderAPIView.as_view(), name='verify-otp'),
    path('updateBusinessOverview/', BusinessOverviewAPIView.as_view(), name='update-business-overview'),
    path('updateBusinessDetails/', BusinessDetailsAPIView.as_view(), name='update-business-details'),
    path('updateDocumentVerification/', DocumentVerificationAPIView.as_view(), name='update-document-verify'),
    
    path('forgotPassword/', ForgotPasswordAPIView.as_view(), name='forgot-password'), # not using for now
    path('resetPassword/', ResetPasswordAPIView.as_view(), name='reset-password'), # not using for now
 
    path('setAccountPassword/', SetPasswordView.as_view(), name="set-account-password"), # not using 
    path('fetchMainUser/', FetchMainUserByID.as_view(), name="fetch-user-by-id"),
    path('updateMainUser/', UpdateMainUserAPIView.as_view(), name="update-user"),
    
    # path('filterAllUsers/', FilterAllUsersAPIView.as_view(), name='filter-all-users'),
    path('fetchAllUsers/', FetchAllUsersAPIView.as_view(), name='filter-all-users'),
    
    path('calendar/bookings/fetchAll/', FetchAllServiceBookingsDataByUserId.as_view(), name='fetch-booking-by-user'),
    
    # path('logout/', LogoutView.as_view(), name='logout-user'),
    path('user/logout/', UserLogoutAPI.as_view(), name='user-logout')

]
