<script setup>
import { useUserListStore } from '@/views/apps/user/useUserListStore'
import UserBioPanel from '@/views/apps/user/view/UserBioPanel.vue'
import UserTabAccount from '@/views/apps/user/view/UserTabAccount.vue'
import UserTabBillingsPlans from '@/views/apps/user/view/UserTabBillingsPlans.vue'
import UserTabConnections from '@/views/apps/user/view/UserTabConnections.vue'
import UserTabNotifications from '@/views/apps/user/view/UserTabNotifications.vue'
import UserTabSecurity from '@/views/apps/user/view/UserTabSecurity.vue'
import axios from '@axios'

const userListStore = useUserListStore()
const route = useRoute()
const userData = ref()
const userTab = ref(null)

const tabs =
  [
    {
      icon: 'tabler-user-check',
      title: 'Account',
    },
    {
      icon: 'tabler-lock',
      title: 'Security',
    },
    {
      icon: 'tabler-currency-dollar',
      title: 'Billing & Plan',
    },
    {
      icon: 'tabler-bell',
      title: 'Notifications',
    },
    {
      icon: 'tabler-link',
      title: 'Connections',
    },
  ]

// userListStore.fetchUser(Number(route.params.id)).then(response => {
//   userData.value = response.data
// })
// fetchUser()

const fetchUser = () => {
  const localStorageUserData = JSON.parse(localStorage.getItem('userData'))

  axios.post(`/api/auth/ServiceProvider/fetchMainUser/?id=${route.params.id}`, {
  }).then(r => {
    if (r.status === 200) {
      userData.value = r.data.user_data

    }

    return null
  }).catch(e => {

    console.error(e)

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
          <VWindowItem>
            <UserTabAccount />
          </VWindowItem>

          <VWindowItem>
            <UserTabSecurity />
          </VWindowItem>

          <VWindowItem>
            <UserTabBillingsPlans />
          </VWindowItem>

          <VWindowItem>
            <UserTabNotifications />
          </VWindowItem>

          <VWindowItem>
            <UserTabConnections />
          </VWindowItem>
        </VWindow>
      </VCol>
    </VRow>
  </section>
</template>
