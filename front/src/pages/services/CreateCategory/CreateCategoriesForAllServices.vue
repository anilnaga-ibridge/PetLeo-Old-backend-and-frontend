<script setup>
import { avatarText } from '@/@core/utils/formatters'
import { paginationMeta } from '@/@fake-db/utils'
import { fetchAllCategoriesGlobal } from '@/apiServices/MainCategories/api'
import { fetchAllMainServicesList } from '@/apiServices/StaticServices/api'
import { convertToReadableDate } from '@/dateTimeHelpers'
import appConfig from '@/services/appConfig'
import { useUserListStore } from '@/views/apps/user/useUserListStore'
import AddNewCategoryForServicesDrawer from '@/views/services/AddNewCategoryForServicesDrawer.vue'
import axios from 'axios'
import { watch, watchEffect } from 'vue'
import { useRoute } from 'vue-router'
import { VDataTableServer } from 'vuetify/labs/VDataTable'

const userListStore = useUserListStore()
const searchQuery = ref('')
const totalPage = ref(1)
const totalUsers = ref(0)
const users = ref([])
const isSnackbarVisible = ref(false);
const snackbarColor = ref('success');
const snacMsg = ref('');
const isAddNewCategoryDrawerVisible = ref(false)
const isEditCategoryDrawerVisible = ref(false)
const editCategoryDetailData = ref(null)
const isDeleteDialogVisible = ref(false)
const categoryIdToDelete = ref(null)
const servicesChoiceData = ref([]);
const route = useRoute()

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
        title: 'Image',
        key: 'categoryImage'
    },
    {
        title: 'Category Name',
        key: 'name',
    },
    {
        title: 'Service Name',
        key: 'servicesData',
    },
    {
        title: 'Updated At',
        key: 'updatedAt',
    },
    {
        title: 'Created At',
        key: 'createdAt',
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

const fetchAllCategories = async () => {
    try {
        let data = {
            q: searchQuery.value,
            options: options.value,
            page_size: options.value.itemsPerPage,
            page: options.value.page,
        }
        const response = await fetchAllCategoriesGlobal(data, route.query.userId);
        if (response.status === 200) {
            users.value = response.data.categories;
            totalUsers.value = response.data.total_count;
            totalPage.value = response.data.pages;
        }
    } catch (error) {
        console.error(error);
        handleResponseError(error)
    }
}

watchEffect(fetchAllCategories)

const switchStatus = async (item) => {

    const previousStatus = item.status;
    try {
        // const response = await axios.post(`/api/auth/CategoriesForServices/services/switch/categories/?userId=${route.query.userId ?? appConfig.USER_ID}`, {
        const response = await axios.post(`/api/auth/SuperAdmin/service/category/switch/?userId=${route.query.userId ?? appConfig.USER_ID}`, {
            id: item.id,
            status: item.status
        },
            // {
            //     headers: {
            //         'Authorization': `Bearer ${accessToken}`,
            //         'Content-Type': 'application/json'
            //     }
            // }
        );
        if (response.status === 200) {
            handleResponseSuccess(response)
            await fetchAllCategories();
        }
    } catch (e) {
        console.error(e);
        handleResponseError(e)
        item.status = previousStatus;

    }
}

const editCategoriesForAllServices = async data => {
    editCategoryDetailData.value = data
    isAddNewCategoryDrawerVisible.value = true
    isEditCategoryDrawerVisible.value = true
}

const confirmDelete = (id) => {
    categoryIdToDelete.value = id
    isDeleteDialogVisible.value = true
}

const deleteCategory = async id => {
    if (categoryIdToDelete.value) {
        // await axios.post(`/api/auth/SuperAdmin/services/delete/categories/?id=${categoryIdToDelete.value}&userId=${route.query.userId ?? appConfig.USER_ID}`, {
        await axios.post(`/api/auth/SuperAdmin/service/category/delete/?id=${categoryIdToDelete.value}&userId=${route.query.userId ?? appConfig.USER_ID}`, {
        },
            // {
            //     headers: {
            //         'Authorization': `Bearer ${accessToken}`,
            //         'Content-Type': 'application/json'
            //     }
            // }
        ).then(async response => {
            1
            if (response.status === 204) {
                handleResponseSuccess(response)
                isDeleteDialogVisible.value = false
                await fetchAllCategories()
            }
        }).catch(e => {
            console.error(e)
            handleResponseError(e)
        })
    }

}

const addNewCategory = () => {
    editCategoryDetailData.value = null
    isAddNewCategoryDrawerVisible.value = true
}

watch(isAddNewCategoryDrawerVisible, (newValue, oldvalue) => {
    if (!newValue && oldvalue) {
        fetchAllCategories()
    }
})

const getAllMainServicesList = async (data) => {
    try {
        const response = await fetchAllMainServicesList(data)
        if (response.status === 200) {
            servicesChoiceData.value = response.data
        }
    } catch (error) {
        console.error(error);
    }
}
watchEffect(() => {
    getAllMainServicesList()
});

</script>

<template>
    <section>
        <VRow>
            <VCol cols="12">
                <VCard title="Categories">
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
                            <VBtn prepend-icon="tabler-plus" @click="addNewCategory">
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
                        <template #item.categoryImage="{ item }">
                            <div class="d-flex align-center">
                                <VAvatar size="34" :variant="!item.raw.categoryImage ? 'tonal' : null"
                                    :color="item.raw.status ? 'success' : 'error'" class="me-3">
                                    <VImg v-if="item.raw.categoryImage" :src="item.raw.categoryImage" />
                                    <span v-else>{{ avatarText(item.raw.subCategory) }}</span>
                                </VAvatar>

                                <div class="d-flex flex-column">
                                    <h6 class="text-base">
                                        <span class="text-capitalize font-weight-medium fontColor">{{
                                            item.raw.subCategory
                                        }}</span>
                                    </h6>

                                </div>
                            </div>
                        </template>

                        <template #item.servicesData="{ item }">
                            <span class="text-capitalize font-weight-medium">{{ item.raw.servicesData.display
                            }}</span>
                        </template>

                        <!-- Created At -->
                        <template #item.createdAt="{ item }">
                            <span class="text-capitalize font-weight-medium">{{
                                convertToReadableDate(item.raw.createdAt) }}</span>
                        </template>

                        <!--Updated At -->
                        <template #item.updatedAt="{ item }">
                            <span class="text-capitalize font-weight-medium">{{
                                convertToReadableDate(item.raw.updatedAt) }}</span>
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

                            <IconBtn @click="editCategoriesForAllServices(item.raw)">
                                <VIcon icon="tabler-edit" />
                            </IconBtn>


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

<VListItem @click="editCategoriesForAllServices(item.raw)">
    <template #prepend>
                                                <VIcon icon="tabler-pencil" />
                                            </template>
    <VListItemTitle>Edit</VListItemTitle>
</VListItem>


<VListItem @click="confirmDelete(item.raw.id)">
    <template #prepend>
                                                <VIcon icon="tabler-trash" />
                                            </template>
    <VListItemTitle>Delete</VListItemTitle>
</VListItem>
</VList>
</VMenu>
</VBtn> -->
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
                <AddNewCategoryForServicesDrawer v-if="isAddNewCategoryDrawerVisible"
                    v-model:isDrawerOpen="isAddNewCategoryDrawerVisible"
                    :editData="isEditCategoryDrawerVisible ? editCategoryDetailData : null"
                    :servicesData="servicesChoiceData" @facility-data="addNewUser" :userId="route.query.userId" />
            </VCol>
        </VRow>

        <VDialog v-model="isDeleteDialogVisible" max-width="400px">
            <VCard>
                <VCardTitle class="headline">Confirm Deletion</VCardTitle>
                <VCardText>Are you sure you want to delete this category?</VCardText>
                <VCardActions>
                    <VSpacer />
                    <VBtn color="primary" text @click="isDeleteDialogVisible = false">
                        Cancel
                    </VBtn>
                    <VBtn color="error" text @click="deleteCategory">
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
