<script setup>
import { paginationMeta } from '@/@fake-db/utils'
import { fetchPermissions, hasPermission } from '@/apiServices/assignRolesAndPermissions'
import appConfig from '@/services/appConfig'
import { useUserListStore } from '@/views/apps/user/useUserListStore'
import AddNewWalkingDurationDrawer from '@/views/services/Walking/AddNewWalkingDurationDrawer.vue'
import axios from 'axios'
import { watch, watchEffect } from 'vue'
import { useRoute } from 'vue-router'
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

const isAddNewWalkingDurationDrawerVisible = ref(false)
const isEditwalkingDurationDrawerVisible = ref(false)
const isDeleteDialogVisible = ref(false)
const walkingDurationIdToDelete = ref(null)
const editWalkingDurationData = ref()
const route = useRoute()

const filterPermissions = fetchPermissions(route)
const canCreate = hasPermission('create')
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
        title: 'ID',
        key: 'id',
    },
    {
        title: 'Duration',
        key: 'durations',
    },
    {
        title: 'Created By',
        key: 'user.fullName'
    },
    {
        title: 'Default Price',
        key: 'price',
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

const fetchWalkingDurations = async () => {
    try {
        const response = await axios.post(`/api/auth/Service/Walking/duration/fetchAll/`, {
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
            users.value = response.data.durations;
            totalUsers.value = response.data.total_count;
            totalPage.value = response.data.pages;
        }
    } catch (error) {
        console.error(error);
        handleResponseError()
    }
}

const switchStatus = async (item) => {
    const previousStatus = item.status;
    try {
        const response = await axios.post(`/api/auth/Service/Walking/duration/switch/`, {
            id: item.id,
            status: item.status,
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
            await fetchWalkingDurations();
        }
    } catch (e) {
        console.error(e);
        item.status = previousStatus;
        item.blocked = previousblocked;
        handleResponseError(e)
    }
}

const addNewUser = async durationData => {
    userListStore.addUser(durationData)
    // refetch User
    await fetchWalkingDurations()
}

const editDurationList = async data => {
    editWalkingDurationData.value = data
    isAddNewWalkingDurationDrawerVisible.value = true
    isEditwalkingDurationDrawerVisible.value = true

}

const confirmDelete = (id) => {
    walkingDurationIdToDelete.value = id
    isDeleteDialogVisible.value = true
}

const deleteDuration = async id => {
    if (walkingDurationIdToDelete.value) {
        await axios.post(`/api/auth/Service/Walking/duration/delete/?id=${walkingDurationIdToDelete.value}`, {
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
                await fetchWalkingDurations()
            }
        }).catch(e => {
            console.error(e)
            handleResponseError(e)
        })
    }
}

const addNewWalkingDuration = () => {
    editWalkingDurationData.value = null
    isAddNewWalkingDurationDrawerVisible.value = true
}

watch(fetchWalkingDurations())
watch(isAddNewWalkingDurationDrawerVisible, (newValue, oldvalue) => {
    if (!newValue && oldvalue) {
        fetchWalkingDurations()
    }
})
watch([searchQuery, selectedPlan, selectedRole, selectedStatus, options], () => {
    fetchWalkingDurations()
})
</script>

<template>
    <section>

        <VRow>
            <VCol cols="12">
                <VCard title="Duration List">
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
                            <VBtn prepend-icon="tabler-plus" @click="addNewWalkingDuration" :disabled="!canCreate">
                                Add New
                            </VBtn>
                        </div>
                    </VCardText>

                    <VDivider />

                    <!-- SECTION datatable -->
                    <VDataTableServer v-model:items-per-page="options.itemsPerPage" v-model:page="options.page"
                        :items="users" :items-length="totalUsers" :headers="headers" class="text-no-wrap"
                        @update:options="options = $event">

                        <!--Duration ID -->
                        <template #item.id="{ item }">
                            <span class="text-capitalize font-weight-medium">#{{ item.raw.id }}</span>
                        </template>
                        <!-- Price -->
                        <template #item.price="{ item }">
                            <span class="text-capitalize font-weight-medium">₹ {{ item.raw.price
                                }}</span>
                        </template>

                        <!--Service Duration -->
                        <template #item.durations="{ item }">
                            <span v-if="item.raw.hours != 0" class="text-capitalize font-weight-medium">{{
                                item.raw.hours }} hours</span>
                            <span v-if="item.raw.minutes != 0" class="text-capitalize font-weight-medium">{{
                                item.raw.minutes }}
                                minutes</span>

                        </template>

                        <!--Updated At -->
                        <template #item.staff="{ item }">
                            <span class="text-capitalize font-weight-medium">
                                {{ item.raw.staff?.length }}

                            </span>
                            <VTooltip location="top">
                                <template #activator="{ props }">
                                    <VIcon v-bind="props" class="text-capitalize font-weight-medium"
                                        icon="tabler-square-rounded-plus-filled" @click="addUpdateStaff(item.raw)"
                                        color="primary" :disabled="!canEdit">
                                    </VIcon>
                                </template>
                                <span>Assign Staff to Service</span>
                            </VTooltip>
                        </template>

                        <!-- Status -->
                        <template #item.status="{ item }">
                            <VSwitch v-model="item.raw.status" @update:model-value="switchStatus(item.raw)"
                                :disabled="!canEdit" />
                        </template>

                        <!-- Delete -->
                        <template #item.actions="{ item }">
                            <IconBtn @click="confirmDelete(item.raw.id)" :disabled="!canDelete">
                                <VIcon color="error" icon="tabler-trash" />
                            </IconBtn>

                            <IconBtn @click="editDurationList(item.raw)" :disabled="!canEdit">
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
                <AddNewWalkingDurationDrawer v-if="isAddNewWalkingDurationDrawerVisible"
                    v-model:isDrawerOpen="isAddNewWalkingDurationDrawerVisible"
                    :durationData="isEditwalkingDurationDrawerVisible ? editWalkingDurationData : null"
                    @facility-data="addNewUser" :userId="route.query.userId" />
            </VCol>
        </VRow>

        <VDialog v-model="isDeleteDialogVisible" max-width="400px">
            <VCard>
                <VCardTitle class="headline">Confirm Deletion</VCardTitle>
                <VCardText>Are you sure you want to delete this service facility?</VCardText>
                <VCardActions>
                    <VSpacer />
                    <VBtn color="primary" text @click="isDeleteDialogVisible = false">
                        Cancel
                    </VBtn>
                    <VBtn color="error" text @click="deleteDuration">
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
                <VBtn style="background-color: aliceblue !important;" color="primary" @click="isSnackbarVisible = false">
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
