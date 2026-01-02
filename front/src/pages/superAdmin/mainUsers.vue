<script setup>
import { avatarText } from '@/@core/utils/formatters'
import { paginationMeta } from '@/@fake-db/utils'
import { fetchAllMainServicesList } from '@/apiServices/StaticServices/api'
import appConfig from '@/services/appConfig'
import AddNewUserDrawer from '@/views/apps/user/list/AddNewUserDrawer.vue'
import { useUserListStore } from '@/views/apps/user/useUserListStore'
import viewServiceOfServiceProviderDrawer from '@/views/serviceProvider/viewServiceOfServiceProviderDrawer.vue'
import axios from '@axios'
import { watch } from 'vue'
import { VDataTableServer } from 'vuetify/labs/VDataTable'

const userListStore = useUserListStore()
const searchQuery = ref('')
const selectedRole = ref()
const selectedPlan = ref()
const selectedStatus = ref()
const totalPage = ref(1)
const totalUsers = ref(0)
const users = ref([])
const serviceItems = ref([])
const snacMsg = ref('')
const isSnackbarVisible = ref(false)
const snackbarColor = ref('success')

const mainUserIdToDelete = ref()
const isDeleteDialogVisible = ref(false)
const isAddNewUserDrawerVisible = ref(false)
const isShowServiceDurationDrawerOpen = ref(false);
const servicesDetails = ref([])

const usersCount = ref(0)
const activeUsers = ref(0)
const paidUsers = ref(0)
const pendingUsers = ref(0)

const options = ref({
    page: 1,
    itemsPerPage: 10,
    sortBy: [],
    groupBy: [],
    search: undefined,
})

// Headers
const headers = [
    {
        title: 'User',
        key: 'fullName',
    },
    {
        title: 'Plan',
        key: 'currentPlan',
    },
    {
        title: 'Role',
        key: 'user_role',
    },
    // {
    //     title: 'Contact',
    //     key: 'contact',
    // },
    {
        title: 'Subscription Expiry',
        key: 'subscriptions',
    },
    {
        title: 'Documents',
        key: 'is_allFields_verified'
    },
    {
        title: 'Status',
        key: 'activity_status',
    },
    {
        title: 'Actions',
        key: 'actions',
        sortable: false,
    },
]
const handleResponseError = (error) => {
    console.error(error)
    const status = error.response?.data?.status

    snacMsg.value = error.response?.data?.error || 'An error occurred'
    isSnackbarVisible.value = true
    snackbarColor.value = 'error'
}
const handleResponseSuccess = (response) => {
    // Extract the success message from the response if available
    const successMessage = response.data?.message || 'Operation completed successfully.';

    // Update the snackbar message with the success message
    snacMsg.value = successMessage;
    isSnackbarVisible.value = true;  // Show the snackbar
    snackbarColor.value = 'success';  // Set the snackbar to display success styling
}

const fetchAllServicesForDropDown = async () => {
    try {
        const response = await fetchAllMainServicesList()
        if (response.status === 200) {
            serviceItems.value = response.data
        }
    } catch (error) {
        console.log(error);
    }
}

// Get token from storage
let accessToken;

const rawToken = localStorage.getItem('accessToken');
if (!rawToken) {
    throw new Error('No access token found');
}

// Parse token (handle cases where it's stored as JSON string)
try {
    accessToken = JSON.parse(rawToken);
} catch (e) {
    accessToken = rawToken; // If it's not JSON, use directly
}

const fetchUsers = async () => {
    try {
        const response = await axios.post(`/api/auth/ServiceProvider/fetchAllUsers/`, {
            q: searchQuery.value,
            activity_status: selectedStatus.value,
            plan: selectedPlan.value,
            role: selectedRole.value,
            options: options.value,
            page_size: options.value.itemsPerPage || 10,
            page: options.value.page || 1,
        },
            {
                headers: {
                    Authorization: `Bearer ${accessToken}`,
                    "Content-Type": "application/json",
                }
            }
        );
        if (response.status === 200) {

            const data = response.data.users || [];

            users.value = data;
            usersCount.value = data.length;

            activeUsers.value = data.filter(user => user.activity_status === 'active').length;
            pendingUsers.value = data.filter(user => user.activity_status === 'in_active').length;
            paidUsers.value = data.filter(user => user.subscriptions && user.subscriptions.length > 0).length;

            totalUsers.value = response.data.total_count;
            totalPage.value = response.data.pages;
        }

        // totalUsers.value = data.count;
    } catch (error) {
        handleResponseError(error)
        console.log(error);
    }
};

const confirmDelete = (id) => {
    console.log('id:', id);

    mainUserIdToDelete.value = id
    isDeleteDialogVisible.value = true
}
const deleteUser = async (id) => {
    console.log('delete api called');
    console.log('mainUserIdToDelete.value', mainUserIdToDelete.value);

    if (mainUserIdToDelete.value) {

        try {
            const response = await axios.post(`/api/auth/SuperAdmin/delete/mainUser/?main_userId=${mainUserIdToDelete.value}`, {
                is_superuser: true
                // main_userId: id,
            },
                // {
                //     headers: {
                //         // Authorization: `Bearer ${accessToken}`,
                //         "Content-Type": "application/json",
                //         "user-role": appConfig.user_role, 
                //     }
                // }
            )
            if (response.status == 200) {
                isDeleteDialogVisible.value = false
                await fetchUsers()
                handleResponseSuccess(response)

            }
        } catch (error) {
            handleResponseError(error)
            console.log(error);
        }
    }
}
// 👉 search filters
const roles = [
    {
        title: 'Company',
        value: 'company',
    },
    {
        title: 'Individual',
        value: 'individual',
    },
]

const plans = [
    {
        title: 'Basic',
        value: 'basic',
    },
    {
        title: 'Gold',
        value: 'gold',
    },
    {
        title: 'Premium',
        value: 'premium',
    },
]

const activity_status = [
    {
        title: 'Pending',
        value: 'pending',
    },
    {
        title: 'Active',
        value: 'active',
    },
    {
        title: 'Inactive',
        value: 'in_active',
    },
]

const addNewUser = () => {
    isAddNewUserDrawerVisible.value = true
}

// 👉 List
const userListMeta = computed(() => [
    {
        icon: 'tabler-user',
        color: 'primary',
        title: 'Session',
        stats: usersCount.value.toLocaleString(),
        percentage: 0,
        subtitle: 'Total Users',
    },
    {
        icon: 'tabler-user-plus',
        color: 'error',
        title: 'Paid Users',
        stats: paidUsers.value.toLocaleString(),
        percentage: 0,
        subtitle: 'Active Subscriptions',
    },
    {
        icon: 'tabler-user-check',
        color: 'success',
        title: 'Active Users',
        stats: activeUsers.value.toLocaleString(),
        percentage: 0,
        subtitle: 'Currently Active',
    },
    {
        icon: 'tabler-user-exclamation',
        color: 'warning',
        title: 'Pending Users',
        stats: pendingUsers.value.toLocaleString(),
        percentage: 0,
        subtitle: 'Not Active',
    },
]);

const ViewServices = (servicesData) => {
    ('servicesData', servicesData);

    servicesDetails.value = servicesData;
    isShowServiceDurationDrawerOpen.value = true
}
watch(fetchAllServicesForDropDown)
watch(fetchUsers)

watch(isAddNewUserDrawerVisible, (newValue, oldvalue) => {
    if (!newValue == oldvalue) {
        fetchUsers()
    }
})
watch(isShowServiceDurationDrawerOpen, (newValue, oldvalue) => {
    if (newValue != oldvalue) {
        fetchUsers();
    }
})
watch([searchQuery, selectedPlan, selectedRole, selectedStatus, serviceItems, options], () => {
    fetchUsers();
})
</script>

<template>
    <section>
        <VRow>
            <VCol v-for="meta in userListMeta" :key="meta.title" cols="12" sm="6" lg="3">
                <VCard>
                    <VCardText class="d-flex justify-space-between">
                        <div>
                            <span>{{ meta.title }}</span>
                            <div class="d-flex align-center gap-2 my-1">
                                <h6 class="text-h4">
                                    {{ meta.stats }}
                                </h6>
                                <span :class="meta.percentage > 0 ? 'text-success' : 'text-error'">( {{ meta.percentage
                                    > 0 ? '+' : '' }} {{ meta.percentage }}%)</span>
                            </div>
                            <span>{{ meta.subtitle }}</span>
                        </div>

                        <VAvatar rounded variant="tonal" :color="meta.color" :icon="meta.icon" />
                    </VCardText>
                </VCard>
            </VCol>

            <VCol cols="12">
                <VCard title="Clients">
                    <!-- 👉 Filters -->
                    <VCardText>
                        <VRow>
                            <!-- 👉 Select Role -->
                            <VCol cols="12" sm="4">
                                <AppSelect v-model="selectedRole" label="Select Role" :items="roles" clearable
                                    clear-icon="tabler-x" />
                            </VCol>
                            <!-- 👉 Select Plan -->
                            <VCol cols="12" sm="4">
                                <AppSelect v-model="selectedPlan" label="Select Plan" :items="plans" clearable
                                    clear-icon="tabler-x" />
                            </VCol>
                            <!-- 👉 Select Status -->
                            <VCol cols="12" sm="4">
                                <AppSelect v-model="selectedStatus" label="Select Status" :items="activity_status"
                                    clearable clear-icon="tabler-x" />
                            </VCol>
                        </VRow>
                    </VCardText>

                    <VDivider />

                    <VCardText class="d-flex flex-wrap py-4 gap-4">
                        <div class="me-3 d-flex gap-3">
                            <AppSelect :model-value="options.itemsPerPage" :items="[
                                { value: 10, title: '10' },
                                { value: 25, title: '25' },
                                { value: 50, title: '50' },
                                { value: 100, title: '100' },
                                { value: -1, title: 'All' },
                            ]" style="width: 6.25rem !important;"
                                @update:model-value="options.itemsPerPage = parseInt($event, 10)" />
                        </div>
                        <VSpacer />

                        <div class="app-user-search-filter d-flex align-center flex-wrap gap-4">
                            <!-- 👉 Search  -->
                            <div style="inline-size: 10rem !important;">
                                <AppTextField v-model="searchQuery" placeholder="Search" density="compact" />
                            </div>

                            <!-- 👉 Export button -->
                            <VBtn variant="tonal" color="secondary" prepend-icon="tabler-screen-share">
                                Export
                            </VBtn>

                            <!-- 👉 Add user button -->
                            <VBtn prepend-icon="tabler-plus" @click="addNewUser()">
                                Add New User
                            </VBtn>
                        </div>
                    </VCardText>

                    <VDivider />

                    <!-- SECTION datatable -->
                    <VDataTableServer v-model:items-per-page="options.itemsPerPage" v-model:page="options.page"
                        :items="users" :items-length="totalUsers" :headers="headers" class="text-no-wrap"
                        @update:options="options = $event">
                        <!-- User -->
                        <template #item.fullName="{ item }">
                            <div class="d-flex align-center">

                                <VAvatar class="me-3" size="34" :variant="!item.raw.avatar ? 'tonal' : null"
                                    :color="item.raw.is_allFields_verified ? 'success' : 'error'">
                                    <VImg v-if="item.raw.avatar" :src="item.raw.avatar" />
                                    <span class="" v-else>{{ avatarText(item.raw.fullName) }}</span>
                                </VAvatar>

                                <div class="d-flex flex-column">
                                    <span label class="text-base font-weight-medium">
                                        {{ item.raw.fullName }}
                                    </span>
                                    <span class="text-sm text-medium-emphasis">@{{ item.raw.email }}</span>
                                </div>
                            </div>
                        </template>

                        <template #item.currentPlan="{ item }">
                            <div class="d-flex align-center gap-4">
                                <!-- If currentPlan exists -->
                                <template v-if="item.raw.currentPlan && item.raw.currentPlan.length > 0">
                                    <!-- For company users: show each plan as a separate chip -->
                                    <template v-if="item.raw.user_role === 'company'">
                                        <VChip v-for="plan in item.raw.currentPlan" :key="plan.id" label color="warning"
                                            class="text-capitalize">
                                            {{ plan.title }}
                                        </VChip>
                                    </template>

                                    <!-- For individual users: join plan titles into one chip -->
                                    <template v-else-if="item.raw.user_role === 'individual'">
                                        <VChip label color="warning" class="text-capitalize">
                                            {{item.raw.currentPlan.map(plan => plan.title).join(', ')}}
                                        </VChip>
                                    </template>

                                    <!-- For any other role: fallback to multiple chips -->
                                    <template v-else>
                                        <VChip v-for="plan in item.raw.currentPlan" :key="plan.id" label color="warning"
                                            class="text-capitalize">
                                            {{ plan.title }}
                                        </VChip>
                                    </template>
                                </template>

                                <!-- If no current plan -->
                                <template v-else>
                                    <VChip label color="grey" class="text-capitalize">
                                        No Current Plan
                                    </VChip>
                                </template>
                            </div>
                        </template>


                        <!-- 👉 Role -->
                        <template #item.user_role="{ item }">
                            <div class="d-flex align-center gap-4">
                                <span class="text-capitalize"> {{ item.raw.user_role }}</span>
                            </div>
                        </template>

                        <template #item.subscriptions="{ item }">
                            <div v-if="item.raw.subscriptions.length != 0">
                                <span class="text-capitalize font-weight-medium">{{ item.raw.subscriptions[0].end_date
                                    }}</span>
                            </div>
                            <VChip v-else label color="grey" class="text-capitalize">
                                No subscription
                            </VChip>
                        </template>

                        <template #item.is_allFields_verified="{ item }">
                            <VIcon start
                                :icon="item.raw.is_allFields_verified ? 'tabler-folder-check' : 'tabler-folder-x'"
                                :class="item.raw.is_allFields_verified ? 'icongreen' : 'iconred'" />
                            <VChip size="small" label :class="item.raw.is_allFields_verified ? 'icongreen' : 'iconred'"
                                class="text-capitalize font-weight-medium">{{
                                    item.raw.is_allFields_verified ? 'Submit' : 'Not submit' }}</VChip>
                        </template>

                        <!-- Status -->
                        <template #item.activity_status="{ item }">
                            <VChip
                                :color="item.raw.activity_status.replace(/[^a-zA-Z ]/g, '').toLowerCase() === 'active' ? 'primary' :
                                    item.raw.activity_status.replace(/[^a-zA-Z ]/g, '').toLowerCase() === 'pending' ? 'warning' : 'tonal'"
                                size="small" label class="text-capitalize">
                                {{item.raw.activity_status.replace(/[^a-zA-Z ]/g, '').replace(/\b\w/g, c =>
                                    c.toUpperCase())}}
                            </VChip>

                        </template>

                        <!-- Actions -->
                        <template #item.actions="{ item }">
                            <IconBtn @click="confirmDelete(item.raw.id)">
                                <VIcon color="error" icon="tabler-trash" />
                            </IconBtn>

                        </template>

                        <!-- pagination -->
                        <template #bottom>
                            <VDivider />
                            <div
                                class="d-flex align-center justify-sm-space-between justify-center flex-wrap gap-3 pa-5 pt-3">
                                <p class="text-sm text-disabled mb-0">
                                    {{ paginationMeta(options, totalUsers) }}
                                </p>

                                <VPagination v-model="options.page"
                                    :length="Math.ceil(totalUsers / options.itemsPerPage)"
                                    :total-visible="$vuetify.display.xs ? 1 : Math.ceil(totalUsers / options.itemsPerPage)">
                                    <template #prev="slotProps">
                                        <VBtn variant="tonal" color="default" v-bind="slotProps" :icon="false">
                                            Previous
                                        </VBtn>
                                    </template>

                                    <template #next="slotProps">
                                        <VBtn variant="tonal" color="default" v-bind="slotProps" :icon="false">
                                            Next
                                        </VBtn>
                                    </template>
                                </VPagination>
                            </div>
                        </template>
                    </VDataTableServer>
                    <!-- SECTION -->
                </VCard>

                <!-- 👉 Add New User -->
                <AddNewUserDrawer v-if="isAddNewUserDrawerVisible" v-model:isDrawerOpen="isAddNewUserDrawerVisible"
                    :serviceData="serviceItems" @user-data="addNewUser" />

                <viewServiceOfServiceProviderDrawer v-if="isShowServiceDurationDrawerOpen"
                    v-model:isDrawerOpen="isShowServiceDurationDrawerOpen" :services_details="servicesDetails" />
            </VCol>
        </VRow>

        <VDialog v-model="isDeleteDialogVisible" max-width="400px">
            <VCard>
                <VCardTitle class="headline">Confirm Deletion</VCardTitle>
                <VCardText>Are you sure you want to delete this boarder?</VCardText>
                <VCardActions>
                    <VSpacer />
                    <VBtn color="primary" text @click="isDeleteDialogVisible = false">
                        Cancel
                    </VBtn>
                    <VBtn color="error" text @click="deleteUser">
                        Delete
                    </VBtn>
                </VCardActions>
            </VCard>
        </VDialog>

        <VSnackbar v-model="isSnackbarVisible" timeout="1000" :color="snackbarColor" location="bottom start"
            transition="scroll-y-reverse-transition">
            <div class="text-center">
                {{ snacMsg }}
            </div>
            <template #actions>
                <VBtn style="background-color: aliceblue !important;" color="primary"
                    @click="isSnackbarVisible = false">
                    Close
                </VBtn>
            </template>
        </VSnackbar>
    </section>
</template>

<style lang="scss">
.app-user-search-filter {
    inline-size: 31.6rem !important;
}

.text-capitalize {
    text-transform: capitalize;
}

.user-list-name:not(:hover) {
    color: rgba(var(--v-theme-on-background), var(--v-medium-emphasis-opacity));
}

.icongreen {
    // color: rgb(10, 241, 10)
    color: #28C76F !important;
}

.iconred {
    color: red !important;
}
</style>
