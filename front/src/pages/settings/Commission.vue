<script setup>
import { paginationMeta } from '@/@fake-db/utils'
import appConfig from '@/services/appConfig'
import { useUserListStore } from '@/views/apps/user/useUserListStore'
import AddNewCommissionDialogue from '@/views/settings/AddNewCommissionDialogue.vue'
import { avatarText } from '@core/utils/formatters'
import axios from 'axios'
import { watch, watchEffect } from 'vue'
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

const isAddNewCommissionDialogueVisible = ref(false)
const isEditCommissionDialogueVisible = ref(false)
const editCommissionData = ref(null)
const isDeleteDialogVisible = ref(false)
const commissionIdToDelete = ref(null)
const userId = appConfig.USER_ID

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
        title: 'Title',
        key: 'title',
    },
    {
        title: 'Commission Value',
        key: 'commission_value',
    },

    {
        title: 'Commission Type',
        key: 'commissionType',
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
    isSnackbarVisible.value = true;
    snackbarColor.value = 'success';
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

const fetchCommissions = async () => {
    try {
        const response = await axios.post(`/api/auth/Settings/Commission/fetchAll/?userId=${userId ?? appConfig.USER_ID}`, {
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
            users.value = response.data.results;
            totalUsers.value = response.data.total_count;
            totalPage.value = response.data.pages;
        }
    } catch (error) {
        // console.error(error);
        handleResponseError(error)
    }
}
const switchStatus = async (item) => {
    const previousStatus = item.status;
    const previousblocked = item.blocked
    try {
        const response = await axios.post(`/api/auth/Settings/Commission/switch/?userId=${userId ?? appConfig.USER_ID}`, {
            id: item.id,
            status: item.status,
            blocked: item.blocked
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
            // Optionally, you can fetch updated data from backend
            fetchCommissions();
        }
    } catch (e) {
        console.error(e);
        item.status = previousStatus;
        item.blocked = previousblocked
        handleResponseError(e)
    }
}
const addNewUser = async userData => {
    userListStore.addUser(userData)
    // refetch User
    await fetchCommissions()
}
const editCommission = async data => {
    editCommissionData.value = data
    isAddNewCommissionDialogueVisible.value = true
    isEditCommissionDialogueVisible.value = true
}
const confirmDelete = (id) => {
    commissionIdToDelete.value = id
    isDeleteDialogVisible.value = true
}
const addNewCommission = () => {
    isAddNewCommissionDialogueVisible.value = true
}
const handleDialogClose = () => {
    isAddNewCommissionDialogueVisible.value = false
}
const deleteCommission = async id => {
    if (commissionIdToDelete.value) {
        await axios.post(`/api/auth/Settings/Commission/delete/?pk=${commissionIdToDelete.value}&userId=${userId ?? appConfig.USER_ID}`, {
            // id: commissionIdToDelete.value,

        },
    {
        headers: {
            Authorization: `Bearer ${accessToken}`,
            "Content-Type": "application/json"
        }
    }
    ).then(async r => {
            if (r.status === 204) {
                handleResponseSuccess(r)
                isDeleteDialogVisible.value = false
                await fetchCommissions()
            }
        }).catch(e => {
            console.error(e)
            handleResponseError(e)
        })
    }

}
watchEffect(fetchCommissions)

watch(isAddNewCommissionDialogueVisible, (newValue, oldvalue) => {
    if (!newValue && oldvalue) {
        fetchCommissions()
    }
})

watch([searchQuery, selectedPlan, selectedRole, selectedStatus, options], () => {
    fetchCommissions();
})

</script>

<template>
    <section>

        <VRow>
            <VCol cols="12">
                <VCard>
                    <VCardText class="d-flex flex-wrap py-4 gap-4">
                        <span>Commision</span>
                        <VSpacer />

                        <div class="app-user-search-filter d-flex align-center flex-wrap gap-4">
                            <!-- 👉 Add user button -->
                            <VBtn prepend-icon="tabler-plus" @click="addNewCommission">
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
                                <VAvatar size="34" :variant="!item.raw.avatar ? 'tonal' : undefined"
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

                            <IconBtn @click="editCommission(item.raw)">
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

                <AddNewCommissionDialogue v-if="isAddNewCommissionDialogueVisible"
                    :userData="isEditCommissionDialogueVisible ? editCommissionData : null" 
                    :is-update="isEditCommissionDialogueVisible && editCommissionData ? true : false"
                    :isDrawerOpen="isAddNewCommissionDialogueVisible" @close-dialog="handleDialogClose"
                    @facility-data="addNewUser" :userId="appConfig.USER_ID" />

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
                    <VBtn color="error" text @click="deleteCommission">
                        Delete
                    </VBtn>
                </VCardActions>
            </VCard>
        </VDialog>
        <VSnackbar v-model="isSnackbarVisible" timeout="3000" :color="snackbarColor" location="bottom start"
            transition="scroll-y-reverse-transition">
            <div class="text-center">
                {{ snacMsg }}
            </div>
            <template #actions>
                <VBtn style="background-color: aliceblue !important;" color="primary" @click="isSnackbarVisible = false">
                    Close
                </VBtn>
            </template>
        </VSnackbar>
    </section>

</template>

<style lang="scss">
.app-user-search-filter {
    inline-size: 7.6rem !important;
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

.stylebtnn {
    margin-left: -390px !important;
}
</style>
