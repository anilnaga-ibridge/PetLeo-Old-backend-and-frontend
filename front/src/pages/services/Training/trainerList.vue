<script setup>

import { paginationMeta } from '@/@fake-db/utils'
import { fetchPermissions, hasPermission } from '@/apiServices/assignRolesAndPermissions'
import appConfig from '@/services/appConfig'
import { useUserListStore } from '@/views/apps/user/useUserListStore'
import AddNewTrainerDrawer from '@/views/services/Training/AddNewTrainerDrawer.vue'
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
const isSnackbarVisible = ref(false);
const snackbarColor = ref('success');
const snacMsg = ref('');

const isAddNewTrainerDrawerVisible = ref(false)
const isEditTrainerDrawerVisible = ref(false)
const editTrainerData = ref(null)
const isDeleteDialogVisible = ref(false)
const TrainerIdToDelete = ref(null)
const route = useRoute()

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

// Headers
const headers = [
    {
        title: 'Name',
        key: 'fullName',
    },
    {
        title: 'Contact Number',
        key: 'contact',
    },
    {
        title: 'Verification Status',
        key: 'verificationStatus',
    },

    {
        title: 'Blocked',
        key: 'blocked',
    },

    {
        title: 'Status',
        key: 'status',
    },
    {
        title: 'Actions',
        key: 'actions',
        sortable: false,
    },
]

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

const fetchTrainers = async () => {
    try {
        const response = await axios.post(`/api/auth/Service/Trainer/fetchAll/`, {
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
                    Authorization: `Bearer ${accessToken}`,
                    "Content-Type": "application/json"
                }
            }
        );

        if (response.status === 200) {
            users.value = response.data.trainers;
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
        const response = await axios.post(`/api/auth/Service/Trainer/switch/`, {
            id: item.id,
            status: item.status,
            blocked: item.blocked,
        },
            {
                headers: {
                    Authorization: `Bearer ${accessToken}`,
                    "Content-Type": "application/json"
                }
            }
        );
        if (response.status === 200) {
            handleResponseSuccess(response)
            await fetchTrainers();
        }
    } catch (e) {
        console.error(e);
        item.status = previousStatus;
        item.blocked = previousBlocked;
        handleResponseError(e)
    }
}

const addNewUser = async trainerData => {
    userListStore.addUser(trainerData)
    // refetch User
    await fetchTrainers()
}

const editUser = async data => {
    editTrainerData.value = data
    isAddNewTrainerDrawerVisible.value = true
    isEditTrainerDrawerVisible.value = true
}

const confirmDelete = (id) => {
    TrainerIdToDelete.value = id
    isDeleteDialogVisible.value = true
}

const deleteTrainer = async id => {
    if (TrainerIdToDelete.value) {
        await axios.post(`/api/auth/Service/Trainer/delete/`, {
            id: TrainerIdToDelete.value,

        },
            {
                headers: {
                    Authorization: `Bearer ${accessToken}`,
                    "Content-Type": "application/json"
                }
            }
        ).then(async r => {
            if (r.status === 204) {
                isDeleteDialogVisible.value = false
                await fetchTrainers()
            }
        }).catch(e => {
            console.error(e)
            handleResponseError(e)
        })
    }
}

const addNewTrainer = () => {
    editTrainerData.value = null
    isAddNewTrainerDrawerVisible.value = true
}
watch(fetchTrainers)

watch(isAddNewTrainerDrawerVisible, (newValue, oldvalue) => {
    if (!newValue && oldvalue) {
        fetchTrainers()
    }
})
watch([searchQuery, selectedPlan, selectedRole, selectedStatus], () => {
    fetchTrainers()
})
</script>

<template>
    <section>
        <VRow>
            <VCol cols="12">
                <VCard title="Service Facility">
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
                            <VBtn prepend-icon="tabler-plus" @click="addNewTrainer" :disabled="!canCreate">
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

                        <template #item.fullName="{ item }">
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

                        <!-- Plan -->
                        <template #item.contact="{ item }">
                            <span class="text-capitalize font-weight-medium">+91 {{ item.raw.contact }}</span>
                        </template>

                        <template #item.oneDayPrice="{ item }">
                            <span class="text-capitalize font-weight-medium">₹ {{ item.raw.oneDayPrice }}</span>
                        </template>

                        <template #item.verificationStatus="{ item }">
                            <VChip :color="item.raw.verificationStatus ? 'success' : 'error'" size="small" label
                                class="text-capitalize">
                                {{ item.raw.verificationStatus ? 'Verified' : 'Not Verified' }}
                            </VChip>
                        </template>

                        <template #item.blocked="{ item }">
                            <VSwitch v-model="item.raw.blocked" @update:model-value="switchStatus(item.raw)" />
                        </template>

                        <!-- Status -->
                        <template #item.status="{ item }">
                            <VSwitch v-model="item.raw.status" @update:model-value="switchStatus(item.raw)" />
                        </template>

                        <!-- Delete -->
                        <template #item.actions="{ item }">
                            <IconBtn @click="confirmDelete(item.raw.id)">
                                <VIcon color="error" icon="tabler-trash" />
                            </IconBtn>

                            <IconBtn @click="editUser(item.raw)">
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
                <AddNewTrainerDrawer v-if="isAddNewTrainerDrawerVisible"
                    v-model:isDrawerOpen="isAddNewTrainerDrawerVisible"
                    :trainerData="isEditTrainerDrawerVisible ? editTrainerData : null" @facility-data="addNewUser"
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
                    <VBtn color="error" text @click="deleteTrainer">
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
