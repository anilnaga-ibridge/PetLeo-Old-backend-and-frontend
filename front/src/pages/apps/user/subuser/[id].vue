<script setup>
import { useUserListStore } from '@/views/apps/user/useUserListStore'
import UserBioPanel from '@/views/apps/user/view/UserBioPanel.vue'
import UserTabSecurity from '@/views/apps/user/view/UserTabSecurity.vue'
import axios from '@axios'

const userListStore = useUserListStore()
const route = useRoute()
const userData = ref()
const userTab = ref(null)
const snacMsg = ref('')
const SnackbarColor = ref('success')
const isSnackbarVisible = ref(false)

const tabs =
  [
    // {
    //   icon: 'tabler-user-check',
    //   title: 'Account',
    // },
    {
      icon: 'tabler-lock',
      title: 'Security',
    },

    // {
    //   icon: 'tabler-currency-dollar',
    //   title: 'Billing & Plan',
    // },
    // {
    //   icon: 'tabler-bell',
    //   title: 'Notifications',
    // },
    // {
    //   icon: 'tabler-link',
    //   title: 'Connections',
    // },
  ]

// userListStore.fetchUser(Number(route.params.id)).then(response => {
//   userData.value = response.data
// })
// fetchUser()

const fetchUser = () => {
  const localStorageUserData = JSON.parse(localStorage.getItem('userData'))

  axios.post(`/api/auth/ServiceProvider/getSubuser/?id=${route.params.id}`, {
  }).then(r => {
    if (r.status == 200) {

      snacMsg.value = `Subusers fetched successfully.`
      SnackbarColor.value = 'success'
      isSnackbarVisible.value = true
      userData.value = r.data.subuser_data
    }
    return null
  }).catch(e => {
    console.error(e)
    snacMsg.value = 'Error fetching the subuser details! please try again'
    SnackbarColor.value = 'error'
    isSnackbarVisible.value = true
  })
}

fetchUser()
</script>

<template>
  <section>
    <VRow v-if="userData" class="match-height">
      <VCol cols="12" md="5" lg="4">
        <UserBioPanel :user-data="userData" />
      </VCol>

      <VCol cols="12" md="7" lg="8">
        <VTabs v-model="userTab" class="v-tabs-pill">
          <VTab v-for="tab in tabs" :key="tab.icon">
            <VIcon :size="18" :icon="tab.icon" class="me-1" />
            <span>{{ tab.title }}</span>
          </VTab>
        </VTabs>

        <VWindow v-model="userTab" class="mt-6 disable-tab-transition" :touch="false">
          <!--
            <VWindowItem>
            <UserTabAccount />
            </VWindowItem> 
          -->

          <VWindowItem>
            <UserTabSecurity />
          </VWindowItem>
          <!-- 
          <VWindowItem>
          <UserTabBillingsPlans />
          </VWindowItem> 
        -->

          <!--
          <VWindowItem>
          <UserTabNotifications />
          </VWindowItem>

          <VWindowItem>
          <UserTabConnections />
          </VWindowItem> 
        -->
        </VWindow>
      </VCol>
      <VSnackbar v-model="isSnackbarVisible" timeout="3000" :color="SnackbarColor">
        <div class="text-center">
          {{ snacMsg }}
        </div>
      </VSnackbar>
    </VRow>
  </section>
</template>
