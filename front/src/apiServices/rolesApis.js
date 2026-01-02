import axios from "axios";

export const fetchAllRoles= async() =>{
    try {
        const  response=await axios.post('/api/auth/Roles/fetchAllRoles/');
        return response;
    } catch (error) {
        return error;
    }
}