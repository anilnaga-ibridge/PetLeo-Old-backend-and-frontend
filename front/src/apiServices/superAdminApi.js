// import axios from "axios";

// export const fetchAllCustomers= async(userId) =>{
//     try {
//         const  response=await axios.post(`/api/auth/Customer/fetchAll/?userId=${userId}`);
//         return response;
//     } catch (error) {
//         return error;
//     }
// }

// export const fetchAllBoarders= async() =>{
//     try {
//         const  response=await axios.post('/api/auth/MainApp/BoarderList/fetchAll/');
//         return response;
//     } catch (error) {
//         return error;
//     }
// }

// export const fetchAllServiceFacility= async() =>{
//     try {
//         const  response=await axios.post('/api/auth/MainApp/serviceFacility/fetchAll/');
//         return response;
//     } catch (error) {
//         return error;
//     }
// }

// export const createBoardingBooking = async (data) =>{
//     try {
//         const response=await axios.post('/api/auth/MainApp/BoardingBooking/add/', data);
//         return response;
//     } catch (error) {
//         return error;
//     }
// }

// export const fetchAllBoardingBookings = async(data) => {
    
//     try {
//         const response=await axios.post('/api/auth/MainApp/BoardingBooking/fetchAll/', data);
//         return response;
//     } catch (error) {
//         return error;
//     }
// }

// export const deleteBoardingBooking = async(data) => {
//     try {
//         const response = await axios.post(`/api/auth/MainApp/BoardingBooking/delete/?pk=${data}`);
//         return response
//     } catch (error) {
//         return error
//     }
// }


// export const createVeterinarian = async(data) => {
//     try{
//         const response = await axios.post(`/api/auth/MainApp/Veterinarian/add/`, data,{
//             headers: {
//                 'Content-Type': 'multipart/form-data'
//             }}
//         );
//         return response;
//     }catch(error) {
//         return error
//     }
// }

// export const createVeterinaryBooking = async(data) => {
//     try{
//         const response = await axios.post(`/api/auth/MainApp/Veterinary/Booking/add/`, data);
//         return response;
//     }catch(error) {
//         return error
//     }
// }

// export const fetchAllVeterinaryBookings = async(data) => {
//     try{
//         const response = await axios.post(`/api/auth/MainApp/Veterinary/Booking/fetchAll/`, data);
//         return response;
//     }catch(error) {
//         return error
//     }
// }

// export const addUpdateStaffVeterinary = async (serviceDataId,data) =>{
//     try{
//         const response = await axios.post(`/api/auth/MainApp/Veterinary/service/updateStaff/?pk=${serviceDataId}`,{staff:data});
//         return response;
//     }catch(error) {
//         return error
//     }
// }

// // export const fetchAllVeterinarians = async (data) => {
// //     try {
// //         const response = await axios.post(`/api/auth/MainApp/Veterinarian/fetchAll/`, data);
// //         return response
// //     } catch (error) {
// //         return error
// //     }
// // }

// export const fetchAllVetService = async(data) => {
//     try {
//         const response = await axios.post(`/api/auth/MainApp/Vet/service/fetchAll/`, data);
//         return response
//     } catch (error) {
//         return error
//     }
// }

// export const fetchAllSubCategoriesByCategoryGlobal = async(categoryId) => {
//     try {
//         const response = await axios.post(`/api/auth/MainApp/Veterinary/subcategory/byCategoryId/?category=${categoryId}`)
//         return response;
//     } catch (error) {
//         return error
//     }
// }

// export const deleteVetBooking = async(data, id) => {
//     try {
//         const response = await axios.post(`/api/auth/MainApp/Veterinary/Booking/delete/?pk=${data}`);
//         return response
//     } catch (error) {
//         return error
//     }
// }


// export const addGroomingCategory = async (data) => {
//     try {
//         const response = await axios.post(`/api/auth/MainApp/Grooming/category/add/`, data);
//         return response
//     } catch (error) {
//         return error
//     }
// }

// export const updateGroomingCategory = async(data) => {
//     try {
//         const response = await axios.post(`/api/auth/MainApp/Grooming/category/update/?id=${data}`)
//         return response
//     } catch (error) {
//         return error
//     }
// }

// export const deleteGroomingCategory = async(data) => {
//     try {
//         const response = await axios.post(`/api/auth/MainApp/Grooming/category/?id=${data}`)
//         return response
        
//     } catch (error) {
//         return error
//     }
// };

// export const fetchAllGroomingSubCategories = async (data) => {
//     try {
//         const response = await axios.post(`/api/auth/MainApp/Grooming/category/fetchAll/`, data);
//         return response
//     } catch (error) {
//         return error
//     }
// }

// export const switchGroomingCategoryStatus = async(data) => {
//     try {
//         const response = await axios.post(`/api/auth/MainApp/Grooming/category/switch/?id=${data}`)
//         ('switchGroomingCategoryStatus', response);
//         return response
//     } catch (error) {
//         return error
//     }
// }


// export const addGroomingService = async(data) => {
//     try {
//         const response = await axios.post(`/api/auth/MainApp/Grooming/service/add/`, data);
//         return response
//     } catch (error) {
//         return error
//     }
// }

// export const updateGroomingService = async(data) => {
//     try {
//         const response = await axios.post(`/api/auth/MainApp/Grooming/service/update/?id=${data}`);
//         return response
//     } catch (error) {
//         return error
//     }
// }

// export const deleteGroomingService = async(data) => {
//     try {
//         const response = await axios.post(`/api/auth/MainApp/Grooming/service/delete/?id=${data}`);
//         return response
//     } catch (error) {
//         return error
//     }
// }

// export const fetchAllGroomingServices = async (data) => {
//     try {
//         const response = await axios.post(`/api/auth/MainApp/Grooming/service/fetchAll/`);
//         return response
//     } catch (error) {
//         return error
//     }
// }

// export const switchGroomingServiceStatus = async(data) => {
//     try {
//         const response = await axios.post(`/api/auth/MainApp/Grooming/service/update/?id=${data}`)
//         return response
//     } catch (error) {
//         return error
//     }
// }

// export const addUpdateStaffGrooming = async (serviceDataId,data) =>{
//     try{
//         const response = await axios.post(`/api/auth/MainApp/Grooming/service/updateStaff/?pk=${serviceDataId}`,{staff:data});
//         return response;
//     }catch(error) {
//         return error
//     }
// }

// export const addNewGroomer = async(data) => {
//     try {
//         const response = await axios.post(`/api/auth/MainApp/Groomer/add/`, data)
//         return response
//     } catch (error) {
//         return error
//     }
// }

// export const updateGroomer = async(data) => {
//     try {
//         const response = await axios.post(`/api/auth/MainApp/Groomer/update/?id=${data}`)
//         return response
//     } catch (error) {
//         return error
//     }
// }

// export const deleteGroomer = async(data) => {
//     try {
//         const response = await axios.post(`/api/auth/MainApp/Groomer/delete/?id=${data}`)
//         return response
//     } catch (error) {
//         return error
//     }
// }

// export const fetchAllGroomers = async(data) => {
//     try {
//         const response = await axios.post(`/api/auth/MainApp/Groomer/fetchAll/`, data);
//         return response
//     } catch (error) {
//         return error
//     }
// }

// export const switchGroomerStatus = async(data) => {
//     try {
//         const response = await axios.post(`/api/auth/MainApp/Groomer/switch/?id=${data}`);
//         return response
//     } catch (error) {
//         return error
//     }
// }

// export const createNewGroomingBooking = async(data) => {
//     try {
//         const response = await axios.post(`/api/auth/MainApp/Grooming/Booking/add/`, data);
//         return response
//     } catch (error) {
//         return error
//     }
// }

// export const updateGoomingBooking = async(data) => {
//     try {
//         const response = await axios.post(`/api/auth/MainApp/Grooming/Booking/update/?id=${data}`);
//         return response
//     } catch (error) {
//         return error
//     }
// }

// export const deleteGroomingBooking = async(data) => {
//     try {
//         const response = await axios.post(`/api/auth/MainApp/Grooming/Booking/delete/?pk=${data}`);
//         return response
//     } catch (error) {
//         return error
//     }
// }

// export const fetchAllGroomingBookings = async(data) => {
//     try {
//         const response = await axios.post(`/api/auth/MainApp/Grooming/Booking/fetchAll/`, data);
//         return response
//     } catch (error) {
//         return error
//     }
// }

// export const fetchAllMainServicesList = async(data) => {
//     try {
//         const response = await axios.get(`/api/auth/MainApp/services/forDropdown/`, data);
//         return response;
//     } catch (error) {
//         return error
//     }
// }

// export const fetchAllCategoriesGlobal = async(data) => {
//     try {
//         const response = await axios.post(`/api/auth/MainApp/services/fetchAll/categories/`, data);
//         return response;
//     } catch (error) {
//         return error
//     }
// }

// export const fetchAllCategoriesByServicesGlobal = async(serviceName, userId) => {
//     try {
//         const response = await axios.post(`/api/auth/CategoriesForServices/services/fetchCategories/byServices/`, {
//             serviceName
//         });
//         return response;
//     } catch (error) {
//         return error
//     }
// }

// export const addMoreServiceDuration = async(data) => {
//     try {
//         const response = await axios.post(`/api/auth/MainApp/Training/serviceFacility/serviceDuration/?pk=${data}`)
//         return response 
//     } catch (error) {
//         return error
//     }
// }

// export const addNewTrainer = async(data) => {
//     try {
//        const response = await axios.post(`/api/auth/MainApp/Trainer/add/`, data);
//         return response
//     } catch (error) {
//         return error
//     }
// }

// export const updateTrainer = async(data) => {
//     try {
//         const response = await axios.post(`/api/auth/MainApp/Trainer/update/?id=${data}`)
//         return response
//     } catch (error) {
//         return error
//     }
// }

// export const deleteTrainer = async(data) => {
//     try {
//         const response = await axios.post(`/api/auth/MainApp/Trainer/delete/?id=${data}`)
//         return response
//     } catch (error) {
//         return error
//     }
// }

// export const fetchAllTrainers = async(data) => {
//     try {
//         const response = await axios.post(`/api/auth/MainApp/Trainer/fetchAll/`, data);
//         return response
//     } catch (error) {
//         return error
//     }
// }

// export const fetchAllTrainingServices = async(data) => {
//     try {
//         const response = await axios.post(`/api/auth/MainApp/Training/serviceFacility/fetchAll/`, data)
//         return response      
//     } catch (error) {
//         return error
//     }
// }

// export const addNewTrainingBooking = async(data) => {
//     try {
//         const response = await axios.post(`/api/auth/MainApp/Training/Booking/add/`, data)
//         return response
        
//     } catch (error) {
//         return error
//     }
// }

// export const updateTrainingBooking = async(data) => {
//     try {
//         const response = await axios.post(`/api/auth/MainApp/Training/Booking/update/?pk=${data}`)
//         return response
//     } catch (error) {
//         return response
//     }
// }

// export const deleteTrainingBooking = async(data) => {
//     try {
//         const response = await axios.post(`/api/auth/MainApp/Training/Booking/delete/?pk=${data}`)
//         return response
//     } catch (error) {
//         return error
//     }
// }

// export const fetchAllTrainingBookings = async(data) => {
//     try {
//         const response = await axios.post(`/api/auth/MainApp/Training/Booking/fetchAll/`, data)
//         return response
//     } catch (error) {
//         return error
//     }
// }

