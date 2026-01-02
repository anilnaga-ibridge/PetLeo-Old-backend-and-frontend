<script setup>
import { paginationMeta } from '@/@fake-db/utils'
import { fetchPermissions, hasPermission } from '@/apiServices/assignRolesAndPermissions'
import appConfig from '@/services/appConfig'
import { useUserListStore } from '@/views/apps/user/useUserListStore'
import AddNewBoarderDrawer from '@/views/services/Boarding/AddNewBoarderDrawer.vue'
import { avatarText } from '@core/utils/formatters'
import axios from 'axios'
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
const status = ref()

const isAddNewBoarderDrawerVisible = ref(false)
const isEditBoarderDrawerVisible = ref(false)
const editBoarderData = ref(null)
const isDeleteDialogVisible = ref(false)
const boarderIdToDelete = ref(null)

const snacMsg = ref('')
const isSnackbarVisible = ref(false)
const snackbarColor = ref('success')
const route = useRoute()
const userId = route.query.userId

const filterPermissions = fetchPermissions(route)
const canCreate = hasPermission('create');
const canEdit = hasPermission('edit');
const canDelete = hasPermission('delete');
const canViewOnly = hasPermission('viewOnly');
const canViewGlobally = hasPermission('viewGlobally');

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
        title: 'Name',
        key: 'boarderList.fullName',
    },
    {
        title: 'Contact Number',
        key: 'boarderList.contact',
    },
    {
        title: 'Staff Role',
        key: 'boarderList.user_role',
    },
    {
        title: 'One Day Price',
        key: 'boarderList.oneDayPriceDetails',
    },
    {
        title: 'Verification Status',
        key: 'boarderList.verificationStatus',
    },

    {
        title: 'Blocked',
        key: 'boarderList.blocked',
    },
    {
        title: 'Status',
        key: 'boarderList.status',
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

const fetchBoarders = async () => {
    try {
        const response = await axios.post(`/api/auth/Service/BoarderList/fetchAll/`, {
            q: searchQuery.value,
            status: selectedStatus.value,
            plan: selectedPlan.value,
            user_role: selectedRole.value,
            options: options.value,
            page_size: options.value.itemsPerPage,
            page: options.value.page,
        },
            {
                headers: {
                    'Authorization': `Bearer ${accessToken}`,
                    'Content-Type': 'application/json'
                }
            }
        );
        // currentPage.value = response.data.page;
        if (response.status === 200) {
            users.value = response.data.boarderList;
            totalUsers.value = response.data.total_count;
            totalPage.value = response.data.pages;
        }
    } catch (error) {
        console.error(error);
        handleResponseError(error)
    }
}

const switchStatus = async (item) => {
    const previousStatus = item.status;
    const previousBlocked = item.blocked;
    try {
        const response = await axios.post(`/api/auth/Service/BoarderList/switchStatuses/`, {
            boarderId: item.id,
            status: item.status,
            blocked: item.blocked,
        },
            {
                headers: {
                    'Authorization': `Bearer ${accessToken}`,
                    'Content-Type': 'application/json'
                }
            }
        );
        if (response.status === 200) {
            handleResponseSuccess(response)
            await fetchBoarders()
        }
    } catch (e) {
        console.error(e);
        item.status = previousStatus;
        item.blocked = previousBlocked;
        handleResponseError(e)
    }
}

const addNewUser = async userData => {
    userListStore.addUser(userData)
    // refetch User
    await fetchBoarders()
}

const editUser = async data => {
    editBoarderData.value = data
    isAddNewBoarderDrawerVisible.value = true
    isEditBoarderDrawerVisible.value = true
}

const confirmDelete = (id) => {
    boarderIdToDelete.value = id
    isDeleteDialogVisible.value = true
}

const deleteBoarder = async id => {
    if (boarderIdToDelete.value) {
        await axios.post(`/api/auth/Service/BoarderList/delete/`, {
            boarderId: boarderIdToDelete.value,

        },
            {
                headers: {
                    'Authorization': `Bearer ${accessToken}`,
                    'Content-Type': 'application/json'
                }
            }
        ).then(async r => {
            if (r.status === 204) {
                handleResponseSuccess(r)
                isDeleteDialogVisible.value = false
                await fetchBoarders()
            }
        }).catch(e => {
            console.error(e)
            handleResponseError(e)
        })
    }

}

const addNewBoarder = () => {
    editBoarderData.value = null
    isAddNewBoarderDrawerVisible.value = true
}

watch(fetchBoarders)

watch(isAddNewBoarderDrawerVisible, (newValue, oldvalue) => {
    if (!newValue && oldvalue) {
        fetchBoarders()
    }
})

watch([searchQuery, selectedRole, selectedPlan, selectedStatus, options], () => {
    fetchBoarders()
})

</script>

<template>
    <section>
        <VRow>
            <VCol cols="12">
                <VCard title="Boarder List">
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
                            <div style="inline-size: 10rem !important; ">
                                <AppTextField v-model="searchQuery" placeholder="Search" density="compact" />
                            </div>

                            <!-- 👉 Export button -->
                            <VBtn variant="tonal" color="secondary" prepend-icon="tabler-screen-share">
                                Export
                            </VBtn>

                            <!-- 👉 Add user button -->
                            <VBtn prepend-icon="tabler-plus" @click="addNewBoarder" :disabled="!canCreate">
                                Add New
                            </VBtn>
                        </div>
                    </VCardText>

                    <VDivider />

                    <!-- SECTION datatable -->
                    <VDataTableServer v-model:items-per-page="options.itemsPerPage" v-model:page="options.page"
                        :items="users" :items-length="totalUsers" :headers="headers" class="text-no-wrap"
                        @update:options="options = $event">
                        <!-- User -->

                        <template #item.boarderList.fullName="{ item }">
                            <div class="d-flex align-center">
                                <VAvatar size="34" :variant="!item.raw.avatar ? 'tonal' : null"
                                    :color="item.raw.status ? 'success' : 'error'" class="me-3">
                                    <VImg v-if="item.raw.avatar" :src="item.raw.avatar" />
                                    <span v-else>{{ avatarText(item.raw.fullName) }}</span>
                                </VAvatar>

                                <div class="d-flex flex-column">
                                    <h6 class="text-base">
                                        <span class="text-capitalize font-weight-medium fontColor">{{ item.raw.fullName
                                            }}</span>
                                    </h6>
                                    <span class="text-sm text-medium-emphasis">@{{ item.raw.email }}</span>
                                </div>
                            </div>
                        </template>

                        <template #item.boarderList.contact="{ item }">
                            <span class="text-capitalize font-weight-medium">{{
                                item.raw.contact
                            }}</span>
                        </template>

                        <template #item.boarderList.user_role="{ item }">
                            <VChip label color="info" class="text-capitalize font-weight-medium">{{
                                item.raw.user_role ? item.raw.user_role : 'Individual'
                            }}</VChip>
                        </template>

                        <template #item.boarderList.oneDayPriceDetails="{ item }">
                            <span class="text-capitalize font-weight-medium">₹ {{
                                item.raw.oneDayPriceDetails ? item.raw.oneDayPriceDetails.petBoardingAmountPerDay :
                                    'Specify Per Day Charges. Go to setting and update the per day pricing.'
                            }}</span>
                        </template>

                        <template #item.boarderList.verificationStatus="{ item }">
                            <VChip :color="item.raw.verificationStatus ? 'success' : 'error'" size="small" label
                                class="text-capitalize">
                                {{ item.raw.verificationStatus ? 'Verified' : 'Not Verified' }}
                            </VChip>
                        </template>

                        <template #item.boarderList.blocked="{ item }">
                            <VSwitch v-model="item.raw.blocked" @update:model-value="switchStatus(item.raw)"
                                :disabled="!canEdit" />
                        </template>

                        <!-- Status -->
                        <template #item.boarderList.status="{ item }">
                            <VSwitch v-model="item.raw.status" @update:model-value="switchStatus(item.raw)"
                                :disabled="!canEdit" />
                        </template>

                        <!-- Delete -->
                        <template #item.actions="{ item }">
                            <IconBtn @click="confirmDelete(item.raw.id)" :disabled="!canDelete">
                                <VIcon color="error" icon="tabler-trash" />
                            </IconBtn>

                            <IconBtn @click="editUser(item.raw)" :disabled="!canEdit">
                                <VIcon color="primary" icon="tabler-edit" />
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

                <!-- 👉 Add New User-->
                <AddNewBoarderDrawer v-if="isAddNewBoarderDrawerVisible"
                    v-model:isDrawerOpen="isAddNewBoarderDrawerVisible"
                    :boarderData="isEditBoarderDrawerVisible ? editBoarderData : null" @facility-data="addNewUser"
                    :userId="route.query.userId" />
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
                    <VBtn color="error" text @click="deleteBoarder">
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

.fontColor {
    color: black
}
</style>
