<script setup>
import { paginationMeta } from '@/@fake-db/utils'
import { fetchPermissions, hasPermission } from '@/apiServices/assignRolesAndPermissions'
import appConfig from '@/services/appConfig'
import { useUserListStore } from '@/views/apps/user/useUserListStore'
import { convertToReadableDate } from '@/dateTimeHelpers'
import axios from 'axios'
import { watch } from 'vue'
import { VDataTableServer } from 'vuetify/labs/VDataTable'
import RaiseTicketDialogue from './RaiseTicketDialogue.vue'

const userListStore = useUserListStore()
const searchQuery = ref('')
const selectedRole = ref()
const selectedPriority = ref()
const selectedPlan = ref()
const selectedStatus = ref()
const totalPage = ref(1)
const totalUsers = ref(0)
const users = ref([])
const status = ref()

const isRaiseTicketDialogueVisible = ref(false)
const isEditBoarderDrawerVisible = ref(false)
const editTicketData = ref(null)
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

const statusOptions = [
    {
        title: 'Open',
        value: 'open',
    },
    {
        title: 'In Progress',
        value: 'in_progress',
    },
    {
        title: 'Resolved',
        value: 'resolved',
    },
    {
        title: 'Closed',
        value: 'closed',
    },
]

const priorityOptions = [
    {
        title: 'Low',
        value: 'low',
    },
    {
        title: 'Medium',
        value: 'medium',
    },
    {
        title: 'High',
        value: 'high',
    },
    {
        title: 'urgent',
        value: 'Urgent',
    },
]

// Headers
const headers = [
    {
        title: 'Ticket ID',
        key: 'id',
    },
    {
        title: 'Subject',
        key: 'subject',
    },
    {
        title: 'Description',
        key: 'description',
    },
    {
        title: 'Priority',
        key: 'priority',
    },
    {
        title: 'Status',
        key: 'status',
    },
    {
        title: 'Created At',
        key: 'created_at'
    },
    // {
    //     title: 'Actions',
    //     key: 'actions',
    //     sortable: false,
    // },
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

const FetchUserTickets = async () => {
    try {
        const response = await axios.post(`/api/auth/support/ticket/fetchAll/?userId=${userId ?? appConfig.USER_ID}`, {
            q: searchQuery.value,
            status: selectedStatus.value,
            priority: selectedPriority.value,
            plan: selectedPlan.value,
            user_role: selectedRole.value,
            options: options.value,
            page_size: options.value.itemsPerPage,
            page: options.value.page,
        });


        // currentPage.value = response.data.page;
        if (response.status === 200) {
            users.value = response.data.tickets;
            totalUsers.value = response.data.total_count;
            totalPage.value = response.data.pages;
        }
    } catch (error) {
        console.error(error);
        handleResponseError(error)
    }
}

watch(FetchUserTickets)

// const switchStatus = async (item) => {
//     const previousStatus = item.status;
//     const previousBlocked = item.blocked;
//     try {
//         const response = await axios.post(`/api/auth/Service/BoarderList/switchStatuses/?userId=${userId ?? appConfig.USER_ID}`, {
//             boarderId: item.id,
//             status: item.status,
//             blocked: item.blocked,

//         });
//         if (response.status === 200) {
//             handleResponseSuccess(response)
//             await FetchUserTickets()
//         }
//     } catch (e) {
//         console.error(e);
//         item.status = previousStatus;
//         item.blocked = previousBlocked;
//         handleResponseError(e)
//     }
// }

const addNewUser = async userData => {
    userListStore.addUser(userData)
    // refetch User
    await FetchUserTickets()
}

// const editUser = async data => {
//     editTicketData.value = data
//     isRaiseTicketDialogueVisible.value = true
//     isEditBoarderDrawerVisible.value = true
// }

// const confirmDelete = (id) => {
//     boarderIdToDelete.value = id
//     isDeleteDialogVisible.value = true
// }

// const deleteBoarder = async id => {
//     if (boarderIdToDelete.value) {
//         await axios.post(`/api/auth/Service/BoarderList/delete/?userId=${userId ?? appConfig.USER_ID}`, {
//             boarderId: boarderIdToDelete.value,

//         }).then(async r => {
//             if (r.status === 204) {
//                 handleResponseSuccess(r)
//                 isDeleteDialogVisible.value = false
//                 await FetchUserTickets()
//             }
//         }).catch(e => {
//             console.error(e)
//             handleResponseError(e)
//         })
//     }

// }

const addNewTicket = () => {
    editTicketData.value = null
    isRaiseTicketDialogueVisible.value = true
}

watch(isRaiseTicketDialogueVisible, (newValue, oldvalue) => {
    if (!newValue && oldvalue) {
        FetchUserTickets()
    }
})

</script>

<template>
    <section>
        <VRow>
            <VCol cols="12">
                <VCard title="Support & Tickets" class="elevation-2">
                    <VDivider />
                    <VCardText class="d-flex flex-wrap py-4 gap-4">
                        <div class="me-3 d-flex gap-3">
                            <AppSelect :model-value="options.itemsPerPage" :items="[
                                { value: 10, title: '10' },
                                { value: 25, title: '25' },
                                { value: 50, title: '50' },
                                { value: 100, title: '100' },
                                { value: -1, title: 'All' },
                            ]" style="width: 6.25rem;"
                                @update:model-value="options.itemsPerPage = parseInt($event, 10)" />
                        </div>

                        <div class="w-50">
                            <VRow>
                                <!-- 👉 Select Role -->
                                <VCol cols="12" sm="4">
                                    <AppSelect v-model="selectedStatus" placeholder="Select status" :items="statusOptions"
                                        clearable clear-icon="tabler-x" />
                                </VCol>
                                <!-- 👉 Select Plan -->
                                <VCol cols="12" sm="4">
                                    <AppSelect v-model="selectedPriority" placeholder="Select priority" :items="priorityOptions"
                                        clearable clear-icon="tabler-x" />
                                </VCol>
                            </VRow>
                           </div>
                        <VSpacer />

                        <div class="app-user-search-filter d-flex align-center flex-wrap gap-4">
                            <!-- 👉 Search  -->
                            <div style="inline-size: 10rem;">
                                <AppTextField v-model="searchQuery" placeholder="Search" density="compact" />
                            </div>

                            <!-- 👉 Export button -->
                            <!-- <VBtn variant="tonal" color="secondary" prepend-icon="tabler-screen-share">
                                Export
                            </VBtn> -->

                            <!-- 👉 Add user button -->
                            <VBtn prepend-icon="tabler-plus" @click="addNewTicket" :disabled="!canCreate">
                                Add New
                            </VBtn>
                        </div>
                    </VCardText>

                    <VDivider />

                    <!-- SECTION datatable -->
                    <VDataTableServer v-model:items-per-page="options.itemsPerPage" v-model:page="options.page"
                        :items="users" :items-length="totalUsers" :headers="headers" class="text-no-wrap"
                        @update:options="options = $event">


                        <!-- Plan -->
                        <template #item.id="{ item }">
                            <VChip label color="primary" class="text-capitalize font-weight-medium">{{ item.raw.id }}</VChip>
                        </template>

                        <template #item.subject="{ item }">
                            <span class="text-capitalize font-weight-medium">{{
                                item.raw.subject
                            }}</span>
                        </template>

                        <template #item.description="{ item }">
                            <span class="text-capitalize font-weight-medium description-text">{{
                                item.raw.description
                            }}</span>
                        </template>

                        <template #item.priority="{ item }">
                            <VChip :color="item.raw.priority == 'low' ? 'success' : 
                            item.raw.priority == 'medium' ? 'info' : 
                            item.raw.priority == 'high' ? 'warning' :
                            item.raw.priority == 'urgent' ? 'error' : 'primary'"
                            class="text-capitalize" label >
                            {{ item.raw.priority }}
                            </VChip>
                        </template>

                        <template #item.status="{ item }">
                            <VChip :color="item.raw.status == 'open' ? 'error' : 
                            item.raw.status == 'in_progress' ? 'info' : 
                            item.raw.status == 'resolved' ? 'warning' : 
                            item.raw.status == 'closed' ? 'success' : 'primary'"
                            class="text-capitalize" label >
                            {{ item.raw.status }}
                            </VChip>
                        </template>

                        <template #item.created_at="{ item }">
                            <span class="text-capitalize font-weight-medium">{{
                                convertToReadableDate(item.raw.created_at)
                                }}</span>
                        </template>


                        <!-- Delete -->
                        <!-- <template #item.actions="{ item }">
                            <IconBtn @click="confirmDelete(item.raw.id)" :disabled="!canDelete">
                                <VIcon color="error" icon="tabler-trash" />
                            </IconBtn>

                            <IconBtn @click="editUser(item.raw)" :disabled="!canEdit">
                                <VIcon color="primary" icon="tabler-edit" />
                            </IconBtn> -->


                            <!-- <VBtn icon variant="text" size="small" color="medium-emphasis">
                                <VIcon size="24" icon="tabler-dots-vertical" />

                                <VMenu activator="parent">
                                    <VList>
                                        <VListItem :to="{ fullName: 'apps-user-view-id', params: { id: item.raw.id } }">
                                            <template #prepend>
                                                <VIcon icon="tabler-eye" />
                                            </template>

<VListItemTitle>View</VListItemTitle>
</VListItem>

<VListItem @click="editUser(item.raw)" :disabled="!canEdit">
    <template #prepend>
                                                <VIcon color="primary" icon="tabler-pencil" />
                                            </template>
    <VListItemTitle>Edit</VListItemTitle>
</VListItem>


<VListItem @click="confirmDelete(item.raw.id)" :disabled="!canDelete">
    <template #prepend>
                                                <VIcon color="error" icon="tabler-trash" />
                                            </template>
    <VListItemTitle>Delete</VListItemTitle>
</VListItem>
</VList>
</VMenu>
</VBtn> -->
                        <!-- </template> -->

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
                <RaiseTicketDialogue v-if="isRaiseTicketDialogueVisible"
                    v-model:isDrawerOpen="isRaiseTicketDialogueVisible" @facility-data="addNewUser" :userId="route.query.userId"/>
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
                <VBtn style="background-color: aliceblue;" color="primary" @click="isSnackbarVisible = false">
                    Close
                </VBtn>
            </template>
        </VSnackbar>
    </section>

</template>

<style lang="scss">
.app-user-search-filter {
    inline-size: 19.6rem;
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

.description-text {
    display: block; /* Ensures it takes full width */
    max-width: 450px; /* Adjust based on layout */
    word-break: break-word; /* Break long words */
    white-space: normal; /* Allows wrapping */
    overflow-wrap: break-word; /* Ensures text wraps */
}
</style>
