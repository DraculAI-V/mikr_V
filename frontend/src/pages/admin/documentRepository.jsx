import React, { useState } from "react";
import DocuRepoAndTraining from "../../features/DocMetaAndTraining/DocumentRepo&Training";
import EditMetaData from "../../features/DocMetaAndTraining/EditMetaData"
import { useSelector } from "react-redux";

const DocumentRepository = () => {
    const selectedDocument = useSelector((state) => state.document.selectedDocument);
    console.log('document seleced', selectedDocument)
    return (
        <>
            {selectedDocument ? <EditMetaData /> : <DocuRepoAndTraining />}
        </>
    )
};

export default DocumentRepository;