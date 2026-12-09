import sys
sys.path.insert(0,'/home/minato/project/tests')
import pytest
from test_st_ged import ged,prepared
from apps.governance import st_ged

@pytest.mark.django_db
def test_code_lookup_non_st_account_reads_private_code(ged,client,user_factory):
    g=ged;values=prepared(g)
    user=user_factory(username='outsider',email='outsider@example.invalid')
    client.force_login(user)
    response=client.get('/api/v1/st/ged/code-lookup/',{'code':'GED-RECETTE-001'})
    assert response.status_code==200,response.content
    data=response.json()
    assert data['norme_id']==g.process.norme_id and data['source_reference'] and data['author']
    assert client.get('/api/v1/st/ged/').status_code==403

@pytest.mark.django_db
def test_three_legal_versions_are_counted_as_duplicate_codes(ged,client):
    g=ged;values=prepared(g);last=None
    for i in range(3):
        values['base_version_id']=last.version_id if last else 0
        last=st_ged.index(g.writer,g.process.pk,**values)
    client.force_login(g.writer)
    response=client.get('/api/v1/st/ged/')
    assert response.status_code==200,response.content
    stats=response.json()['statistics']['conformity']
    assert stats['duplicate_codes']==2 and not stats['reference_unique']
