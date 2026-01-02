<script setup>
import { initialAbility } from '@/plugins/casl/ability'
import { useAppAbility } from '@/plugins/casl/useAppAbility'
import appConfig from '@/services/appConfig'
import axios from 'axios'
import { PerfectScrollbar } from 'vue3-perfect-scrollbar'

const isSnackbarVisible = ref(false)
const snacMsg = ref('')
const snackbarColor = ref('success')
const router = useRouter()
const route = useRoute()
const ability = useAppAbility()
const userData = JSON.parse(localStorage.getItem('userData') || 'null')

const logout = async () => {
  let accessToken;

   const rawToken = localStorage.getItem('accessToken');
   console.log('rawToken:', rawToken);
   
    if (!rawToken) {
      throw new Error('No access token found');
    }

    // Parse token (handle cases where it's stored as JSON string)
    try {
      accessToken = JSON.parse(rawToken);
      console.log('accessToken:', accessToken);
      
    } catch (e) {
      accessToken = rawToken; // If it's not JSON, use directly
    }
  try {
    const userId = appConfig.SUBUSER_ID ?? appConfig.USER_ID

    const response = await axios.post(`/api/auth/ServiceProvider/user/logout/`, {
      user_type: appConfig.user_role,
      userId: userId,
    },
      {
        headers: {
          'Authorization': `Bearer ${accessToken}`,
          'Content-Type': 'application/json'
        }
      }
    );

    if (response.status === 200) {
      const userData = JSON.parse(localStorage.getItem('userData'));

      localStorage.removeItem('userData');
      localStorage.removeItem('accessToken');
      localStorage.removeItem('userAbilities');
      localStorage.removeItem('userEmail');
      localStorage.removeItem('forgot');

      const rolePath =
        userData?.role === 'superAdmin'
          ? '/superAdmin/adminlogin'
          : '/serviceprovider/login';

      // Reset appConfig values
      appConfig.SERVICE_COUNT = 0;
      appConfig.USER_EMAIL = '';
      appConfig.USER_ID = '';
      appConfig.userRolesAndPermissions = '';
      appConfig.user_role = '';

      // Redirect and reset ability
      router.push(rolePath).then(() => {
        ability.update(initialAbility);
      });
    }
  } catch (error) {
    console.error('Logout failed:', error);
 }
};


// const logout = async () => {
//   const response = await axios.post(`/api/auth/ServiceProvider/user/logout/`, {
//     user_type: appConfig.user_role,
//     userId: appConfig.SUBUSER_ID == null || undefined ? appConfig.USER_ID : null,
//   }, console.log('user_type, userId:', appConfig.user_role, appConfig.SUBUSER_ID))
//   if (response.status==200){
//     localStorage.removeItem('userData')
//     localStorage.removeItem('accessToken')

//     const rolePath = userData.role === 'superAdmin' ? '/superAdmin/adminlogin' : '/serviceprovider/login'

//   appConfig.SERVICE_COUNT=0;
//   appConfig.USER_EMAIL="";
//   appConfig.USER_ID="";
//   // appConfig.is_allFields_verified=null;
//   appConfig.userRolesAndPermissions='';
//   appConfig.user_role="";

//   router.push(rolePath).then(() => {

//     // Remove "userAbilities" from localStorage
//     localStorage.removeItem('userAbilities')
//     localStorage.removeItem('userEmail')
//     localStorage.removeItem('forgot')

//     // Reset ability to initial ability
//     ability.update(initialAbility)
//   })
//   }

// }

const showMsg = () => {
  snacMsg.value = `Account verified `
  snackbarColor.value = 'success'
  isSnackbarVisible.value = true
}

const superAdminProfileList = [
  { type: 'divider' },
  {
    type: 'navItem',
    icon: 'tabler-logout',
    title: 'Logout',
    onClick: logout,
  },
]

const userProfileList = [
  { type: 'divider' },
  {
    type: 'navItem',
    icon: 'tabler-user',
    title: 'Profile',
    to: {
      name: 'apps-user-view-id',
      params: {
        id: userData.id ? userData.id : userData.user_id ? userData.user_id : 0
      },
    },
  },
  {
    type: 'navItem',
    icon: 'tabler-settings',
    title: 'Settings',
    to: {
      name: 'pages-account-settings-tab',
      params: { tab: 'account' },
    },
  },
  {
    type: 'navItem',
    icon: 'tabler-credit-card',
    title: 'Billing',
    to: {
      name: 'pages-account-settings-tab',
      params: { tab: 'billing-plans' },
    },
    badgeProps: {
      color: 'error',
      content: '3',
    },
  },
  { type: 'divider' },
  {
    type: 'navItem',
    icon: 'tabler-lifebuoy',
    title: 'Help',
    to: { name: 'pages-help-center' },
  },
  {
    type: 'navItem',
    icon: 'tabler-currency-dollar',
    title: 'Pricing',
    to: { name: 'pages-pricing' },
  },
  {
    type: 'navItem',
    icon: 'tabler-help',
    title: 'FAQ',
    to: { name: 'pages-faq' },
  },
  { type: 'divider' },
  {
    type: 'navItem',
    icon: 'tabler-user-circle',
    title: userData.is_verified ? 'Verified' : 'Not Verfied',
    icon2: userData.is_verified ? 'tabler-circle-check' : 'tabler-circle-x',

    // to: userData.is_verified ? '' : verifyUser(),
    to: userData.is_verified ? '' : { name: 'pages-verifyEmail' },
    badgeProps: {
      color: userData.is_verified ? 'success' : 'error',
      icon: userData.is_verified ? 'tabler-circle-check' : 'tabler-circle-x',
    },
  },
  {
    type: 'navItem',
    icon: 'tabler-logout',
    title: 'Logout',
    onClick: logout,
  },
]

const profileList = userData && userData.role == 'superAdmin' ? superAdminProfileList : userProfileList;

</script>

<template>
  <VBadge dot bordered location="bottom right" offset-x="3" offset-y="3" color="success">
    <VAvatar class="cursor-pointer" :color="!(userData && userData.avatar) ? 'primary' : undefined"
      :variant="!(userData && userData.avatar) ? 'tonal' : undefined">
      <VImg v-if="userData && userData.avatar" :src="userData.avatar" />
      <VIcon v-else icon="tabler-user" />

      <!-- SECTION Menu -->
      <VMenu activator="parent" width="230" location="bottom end" offset="14px">
        <VList>
          <VListItem>
            <template #prepend>
              <VListItemAction start>
                <VBadge dot location="bottom right" offset-x="3" offset-y="3" color="success" bordered>
                  <VAvatar :color="!(userData && userData.avatar) ? 'primary' : undefined"
                    :variant="!(userData && userData.avatar) ? 'tonal' : undefined">
                    <VImg v-if="userData && userData.avatar" :src="userData.avatar" />
                    <VIcon v-else icon="tabler-user" />
                  </VAvatar>
                </VBadge>
              </VListItemAction>
            </template>

            <VListItemTitle class="font-weight-medium">
              {{ userData.fullName || userData.username || userData.fullname }}
            </VListItemTitle>
            <VListItemSubtitle>{{ userData.user_role }}</VListItemSubtitle>
          </VListItem>

          <PerfectScrollbar :options="{ wheelPropagation: false }">
            <template v-for="item in profileList" :key="item.title">
              <VListItem v-if="item.type === 'navItem'" :to="item.to" @click="item.onClick && item.onClick()">
                <template #prepend>
                  <VIcon class="me-2" :icon="item.icon" size="22" />
                </template>

                <VListItemTitle>{{ item.title }}</VListItemTitle>



                <template v-if="item.badgeProps" #append>
                  <VBadge v-if="item.badgeProps.content" v-bind="item.badgeProps" />

                  <VIcon v-if="item.badgeProps.icon" :icon="item.badgeProps.icon" :color="item.badgeProps.color"
                    size="30" />
                </template>
              </VListItem>

              <VDivider v-else class="my-2" />
            </template>
          </PerfectScrollbar>
        </VList>
      </VMenu>
      <!-- !SECTION -->
    </VAvatar>
  </VBadge>

  <VSnackbar v-model="isSnackbarVisible" timeout="3000" :color="snackbarColor">
    <div class="text-center">
      {{ snacMsg }}
    </div>
  </VSnackbar>
</template>
